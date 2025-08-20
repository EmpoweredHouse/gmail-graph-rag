"""
Main graph builder that integrates Gmail, LLM Graph Transformer, and Neo4j.
"""

from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_experimental.graph_transformers.llm import LLMGraphTransformer
from langchain.schema import Document
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from langchain_anthropic import ChatAnthropic
except ImportError:
    ChatAnthropic = None

from .config import get_settings
from .gmail_client import GmailClient
from .email_processor import EmailProcessor
from .neo4j_manager import Neo4jManager


class GmailGraphBuilder:
    """Main class for building knowledge graphs from Gmail emails."""
    
    def __init__(self):
        self.settings = get_settings()
        self.gmail_client = GmailClient()
        self.email_processor = EmailProcessor()
        self.neo4j_manager = Neo4jManager()
        
        # Test Neo4j connection during initialization
        print("🔍 Testing Neo4j connection...")
        if not self.neo4j_manager.test_connection():
            print("⚠️  Neo4j connection test failed - data storage may not work properly")
            print("   Check your Neo4j database configuration and ensure it's running")
        
        self.llm = self._setup_llm()
        self.graph_transformer = self._setup_graph_transformer()
    
    def _setup_llm(self):
        """Setup the LLM for graph extraction."""
        if self.settings.llm_provider == "openai":
            return ChatOpenAI(
                model=self.settings.llm_model,
                openai_api_key=self.settings.openai_api_key,
                temperature=0
            )
        elif self.settings.llm_provider == "anthropic":
            if ChatAnthropic is None:
                raise ImportError(
                    "langchain-anthropic is required for Anthropic models. "
                    "Install with: uv add langchain-anthropic"
                )
            return ChatAnthropic(
                model=self.settings.llm_model,
                anthropic_api_key=self.settings.anthropic_api_key,
                temperature=0,
                max_tokens=4000,  # Increased for better graph extraction
                timeout=120  # 2 minute timeout per request
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {self.settings.llm_provider}")
    
    def _setup_graph_transformer(self) -> LLMGraphTransformer:
        """Setup the LLM Graph Transformer with improved configuration for better extraction."""
        # Define comprehensive node types for email analysis
        allowed_nodes = [
            "Person",       # People mentioned in emails
            "Organization", # Companies, institutions
            "Event",        # Meetings, conferences, deadlines
            "Location",     # Places, addresses, cities
            "Concept",      # Projects, topics, technologies
            "Document",     # Email messages, attachments
            "Email",        # Individual email messages
            "Topic"         # Email subjects and themes
        ]
        
        # Define comprehensive relationship types for email analysis
        allowed_relationships = [
            # Email communication relationships
            ("Person", "SENT_TO", "Email"),
            ("Email", "RECEIVED_FROM", "Person"),
            ("Person", "REPLIED_TO", "Email"),
            ("Email", "REPLY_TO", "Email"),
            
            # Email content relationships
            ("Email", "MENTIONS", "Person"),
            ("Email", "MENTIONS", "Organization"),
            ("Email", "MENTIONS", "Event"),
            ("Email", "MENTIONS", "Location"),
            ("Email", "DISCUSSES", "Concept"),
            ("Email", "RELATED_TO", "Topic"),
            
            # Person-Organization relationships
            ("Person", "WORKS_AT", "Organization"),
            ("Person", "AFFILIATED_WITH", "Organization"),
            ("Person", "COLLABORATES_WITH", "Person"),
            
            # Event relationships
            ("Person", "ATTENDS", "Event"),
            ("Person", "ORGANIZES", "Event"),
            ("Event", "LOCATED_AT", "Location"),
            ("Event", "RELATES_TO", "Concept"),
            
            # Organization relationships
            ("Organization", "PARTNERS_WITH", "Organization"),
            
            # Hierarchical relationships
            ("Person", "REPORTS_TO", "Person"),
            ("Concept", "PART_OF", "Concept"),
            
            # Document relationships
            ("Document", "ATTACHED_TO", "Email"),
            ("Email", "CONTAINS", "Document")
        ]
        
        # Configure transformer with improved settings for better extraction
        return LLMGraphTransformer(
            llm=self.llm,
            allowed_nodes=allowed_nodes,
            allowed_relationships=allowed_relationships,
            node_properties=[
                # Core properties (required for good extraction)
                "name", "type", "description",
                
                # Email-specific properties
                "email", "sender", "recipient", "subject", "date", "content_summary",
                "message_id", "thread_id", "importance", "category",
                
                # Entity-specific properties
                "title", "role", "position", "location", "address", "domain",
                "company", "organization", "department", "team",
                
                # Context properties
                "mentioned_in", "context", "source", "keywords", "topics", 
                "projects", "activities", "expertise", "responsibilities",
                
                # Communication properties
                "communication_type", "relationship_type", "interaction_count",
                "first_contact", "last_contact", "contact_frequency"
            ],
            relationship_properties=[
                # Core relationship properties
                "confidence", "source", "context", "date", "frequency",
                
                # Communication properties
                "communication_type", "importance", "direction", "subject_context",
                "mentioned_in", "relationship_strength", "first_interaction", "last_interaction",
                
                # Email-specific properties
                "email_subject", "email_date", "thread_id", "message_type"
            ],
            strict_mode=False  # Flexible mode for better extraction
        )
    
    def build_graph_from_recent_emails(self, days: int = 30, 
                                     max_emails: int = 100) -> Dict[str, Any]:
        """Build knowledge graph from recent emails."""
        print(f"Fetching emails from the last {days} days...")
        
        # Fetch emails from Gmail
        emails = self.gmail_client.get_emails(days=days, max_results=max_emails)
        print(f"Fetched {len(emails)} emails")
        
        if not emails:
            return {"error": "No emails found"}
        
        # Process emails into documents
        documents = self.email_processor.process_emails(emails)
        print(f"Processed {len(documents)} email documents")
        
        # Extract graph using LLM Graph Transformer with batch processing
        print("Extracting graph entities and relationships...")
        print("🔄 Starting batch-by-batch extraction with detailed progress...")
        sys.stdout.flush()
        
        try:
            graph_documents = self._extract_graph_with_progress(documents)
            print(f"✅ Extraction completed! Generated {len(graph_documents)} graph documents")
        except Exception as e:
            print(f"❌ Batch processing failed, falling back to basic extraction: {e}")
            # Fallback to basic extraction
            graph_documents = self.graph_transformer.convert_to_graph_documents(documents)
            print(f"📊 Fallback extraction completed: {len(graph_documents)} graph documents")
        
        # Debug: Check if graph documents have actual content
        if graph_documents:
            total_nodes = sum(len(getattr(doc, 'nodes', [])) for doc in graph_documents)
            total_rels = sum(len(getattr(doc, 'relationships', [])) for doc in graph_documents)
            print(f"🔍 Debug: Total nodes: {total_nodes}, Total relationships: {total_rels}")
            
            # Show sample of what was extracted
            if total_nodes > 0 and hasattr(graph_documents[0], 'nodes') and graph_documents[0].nodes:
                sample_nodes = graph_documents[0].nodes[:3]
                print(f"🔍 Debug: Sample nodes: {[getattr(n, 'id', 'no-id') for n in sample_nodes]}")
        else:
            print("⚠️  No graph documents generated!")
        
        # Enhance nodes with personalized descriptions before storing (optional)
        if self.settings.skip_node_enhancement:
            print("⏭️  Skipping node enhancement for faster processing...")
            enhanced_graph_documents = graph_documents
        else:
            print("Enhancing nodes with personalized descriptions...")
            enhanced_graph_documents = self._enhance_graph_descriptions(graph_documents)
        
        # Store in Neo4j
        print("Storing graph in Neo4j...")
        self.neo4j_manager.add_graph_documents_with_content(enhanced_graph_documents, documents)
        
        # Get statistics
        stats = self.neo4j_manager.get_statistics()
        
        return {
            "emails_processed": len(emails),
            "graph_documents": len(graph_documents),
            "statistics": stats
        }
    
    def _extract_graph_with_progress(self, documents: List[Document]) -> List[Any]:
        """Extract graph with parallel processing for significant speed improvement."""
        optimal_batch_size = self._calculate_optimal_batch_size(documents)
        all_graph_documents = []
        total_batches = (len(documents) + optimal_batch_size - 1) // optimal_batch_size
        
        print(f"   🚀 Processing {len(documents)} emails in {total_batches} batches of {optimal_batch_size}")
        print(f"   ⚡ Using parallel processing for {self._get_max_workers()} concurrent workers")
        sys.stdout.flush()
        
        # Create batches
        batches = []
        for i in range(0, len(documents), optimal_batch_size):
            batch_num = i // optimal_batch_size + 1
            batch_docs = documents[i:i + optimal_batch_size]
            batches.append((batch_num, batch_docs))
        
        # Process batches in parallel
        start_time = time.time()
        successful_batches = 0
        
        with ThreadPoolExecutor(max_workers=self._get_max_workers()) as executor:
            # Submit all batch processing tasks
            future_to_batch = {
                executor.submit(self._process_batch_parallel, batch_docs, batch_num): batch_num 
                for batch_num, batch_docs in batches
            }
            
            # Collect results as they complete
            completed_batches = 0
            for future in as_completed(future_to_batch):
                batch_num = future_to_batch[future]
                completed_batches += 1
                
                try:
                    batch_result = future.result()
                    if batch_result:
                        all_graph_documents.extend(batch_result)
                        successful_batches += 1
                    
                    # Show progress
                    elapsed = time.time() - start_time
                    avg_time_per_batch = elapsed / completed_batches
                    remaining_batches = total_batches - completed_batches
                    eta = remaining_batches * avg_time_per_batch
                    
                    print(f"   ✅ Batch {batch_num}/{total_batches} complete ({completed_batches}/{total_batches})")
                    print(f"      ⏱️  Elapsed: {elapsed:.1f}s | ETA: {eta:.1f}s | Avg/batch: {avg_time_per_batch:.1f}s")
                    sys.stdout.flush()
                    
                except Exception as e:
                    print(f"   ❌ Batch {batch_num} failed: {str(e)}")
                    continue
        
        print(f"   📊 Successfully processed {successful_batches}/{total_batches} batches")
        
        if successful_batches == 0:
            print("   ⚠️  No batches succeeded, trying fallback approach...")
            # Fallback to sequential processing
            return self._extract_graph_sequential(documents)
        
        total_time = time.time() - start_time
        print(f"   🎉 Parallel processing completed in {total_time:.1f}s")
        print(f"   📊 Average time per batch: {total_time/total_batches:.1f}s")
        
        # Final consolidation step
        print("   🔗 Consolidating extracted graph...")
        return self._consolidate_graph_documents(all_graph_documents)
    
    def _enhance_graph_descriptions(self, graph_documents: List[Any]) -> List[Any]:
        """Enhance graph documents with personalized descriptions."""
        print(f"   🎨 Enhancing descriptions for nodes across {len(graph_documents)} graph documents...")
        
        # Collect all unique nodes for enhancement
        unique_nodes = {}
        for doc in graph_documents:
            for node in getattr(doc, 'nodes', []):
                node_id = getattr(node, 'id', None)
                if node_id and node_id not in unique_nodes:
                    unique_nodes[node_id] = node
        
        print(f"   📋 Found {len(unique_nodes)} unique nodes to enhance")
        
        if not unique_nodes:
            return graph_documents
        
        # Setup LLM for description generation
        if self.settings.llm_provider == "anthropic":
            from langchain_anthropic import ChatAnthropic
            desc_llm = ChatAnthropic(
                model=self.settings.llm_model,
                anthropic_api_key=self.settings.anthropic_api_key,
                temperature=0,
                max_tokens=1000  # Increased for batch processing
            )
        elif self.settings.llm_provider == "openai":
            from langchain_openai import ChatOpenAI
            desc_llm = ChatOpenAI(
                model=self.settings.llm_model,
                openai_api_key=self.settings.openai_api_key,
                temperature=0,
                max_tokens=1000  # Increased for batch processing
            )
        else:
            print("   ⚠️  Unsupported LLM provider for descriptions, skipping enhancement")
            return graph_documents
        
        # Process nodes in larger batches to reduce API calls
        enhanced_nodes = {}
        batch_size = 10  # Increased batch size for better efficiency
        node_items = list(unique_nodes.items())
        
        for i in range(0, len(node_items), batch_size):
            batch = node_items[i:i + batch_size]
            batch_num = i // batch_size + 1
            total_batches = (len(node_items) + batch_size - 1) // batch_size
            
            print(f"   📊 Enhancing batch {batch_num}/{total_batches} ({len(batch)} nodes)...")
            
            # Add rate limiting delay between batches
            if batch_num > 1:
                import time
                time.sleep(1)  # 1 second delay between batches to avoid rate limits
            
            try:
                # Generate descriptions for the entire batch in one API call
                batch_descriptions = self._generate_batch_descriptions(batch, desc_llm)
                
                # Apply descriptions to nodes
                for (node_id, node), description in zip(batch, batch_descriptions):
                    if description:
                        enhanced_node = self._create_enhanced_node(node, description)
                        enhanced_nodes[node_id] = enhanced_node
                        print(f"      ✅ Enhanced: {node_id}")
                    else:
                        enhanced_nodes[node_id] = node  # Keep original if enhancement fails
                        print(f"      ⚠️  Kept original: {node_id}")
                        
            except Exception as e:
                print(f"      ❌ Batch {batch_num} failed: {str(e)[:50]}...")
                # Keep original nodes for this batch
                for node_id, node in batch:
                    enhanced_nodes[node_id] = node
        
        # Update graph documents with enhanced nodes
        enhanced_documents = []
        for doc in graph_documents:
            enhanced_doc_nodes = []
            for node in getattr(doc, 'nodes', []):
                node_id = getattr(node, 'id', None)
                if node_id in enhanced_nodes:
                    enhanced_doc_nodes.append(enhanced_nodes[node_id])
                else:
                    enhanced_doc_nodes.append(node)
            
            # Create new document with enhanced nodes
            enhanced_doc = type(doc)(
                page_content=getattr(doc, 'page_content', ''),
                metadata=getattr(doc, 'metadata', {}),
                nodes=enhanced_doc_nodes,
                relationships=getattr(doc, 'relationships', []),
                source=getattr(doc, 'source', 'gmail_enhanced')  # Add required source field
            )
            enhanced_documents.append(enhanced_doc)
        
        print(f"   ✅ Enhanced {len(enhanced_nodes)} nodes with personalized descriptions")
        return enhanced_documents
    
    def _generate_node_description(self, node, llm) -> str:
        """Generate a personalized description for a single node."""
        node_id = getattr(node, 'id', 'Unknown')
        node_type = getattr(node, 'type', 'Unknown')
        
        # Create personalized prompt based on node type
        prompt = f"""
        Provide a brief, action-oriented description for this {node_type} entity that focuses on its impact and relevance to the user's work:
        
        Entity: {node_id}
        Type: {node_type}
        
        Generate a 1-2 sentence description that explains:
        """
        
        if node_type == "Person":
            prompt += "- Their role in relation to your work/projects and any required follow-ups"
        elif node_type == "Organization":
            prompt += "- Their relationship to your business and any pending matters"
        elif node_type == "Event":
            prompt += "- How it affects your schedule and required preparations"
        elif node_type == "Email":
            prompt += "- Required actions and impact on your work priorities"
        else:
            prompt += "- How it affects your work and any required actions"
        
        prompt += "\n\nBe concise and focus on practical impact, not generic definitions."
        
        try:
            response = llm.invoke(prompt)
            return response.content.strip()
        except Exception as e:
            print(f"      ⚠️  Description generation failed: {str(e)[:30]}...")
            return None
    
    def _generate_batch_descriptions(self, batch: List[tuple], llm) -> List[str]:
        """Generate descriptions for multiple nodes in a single API call."""
        # Prepare batch prompt
        batch_prompt = "Generate brief, action-oriented descriptions for the following entities. Focus on their impact and relevance to work:\n\n"
        
        for i, (node_id, node) in enumerate(batch, 1):
            node_type = getattr(node, 'type', 'Unknown')
            batch_prompt += f"{i}. Entity: {node_id} (Type: {node_type})\n"
        
        batch_prompt += "\nProvide exactly one description per entity, separated by '---'. Each description should be 1-2 sentences focusing on practical impact.\n\n"
        
        # Add type-specific guidance
        batch_prompt += "Guidelines:\n"
        batch_prompt += "- People: Role in relation to work/projects and required follow-ups\n"
        batch_prompt += "- Organizations: Relationship to business and pending matters\n"
        batch_prompt += "- Events: How they affect schedule and required preparations\n"
        batch_prompt += "- Emails: Required actions and impact on work priorities\n"
        batch_prompt += "- Others: How they affect work and required actions\n\n"
        
        batch_prompt += "Format your response as:\n1. [Description for entity 1]\n---\n2. [Description for entity 2]\n---\n...\n"
        
        try:
            response = llm.invoke(batch_prompt)
            content = response.content.strip()
            
            # Parse the response to extract individual descriptions
            descriptions = []
            parts = content.split('---')
            
            for i, part in enumerate(parts):
                if i >= len(batch):  # Safety check
                    break
                    
                # Clean up the description
                desc = part.strip()
                # Remove numbering if present
                if desc and desc[0].isdigit() and '. ' in desc:
                    desc = desc.split('. ', 1)[1]
                
                descriptions.append(desc if desc else None)
            
            # Ensure we have the right number of descriptions
            while len(descriptions) < len(batch):
                descriptions.append(None)
            
            return descriptions[:len(batch)]
            
        except Exception as e:
            print(f"      ⚠️  Batch description generation failed: {str(e)[:30]}...")
            return [None] * len(batch)
    
    def _create_enhanced_node(self, original_node, description: str):
        """Create an enhanced copy of a node with the new description."""
        # Create a copy of the node with enhanced description
        enhanced_node = type(original_node)(
            id=getattr(original_node, 'id', ''),
            type=getattr(original_node, 'type', ''),
            properties={
                **getattr(original_node, 'properties', {}),
                'description': description
            }
        )
        return enhanced_node
    
    def _extract_graph_sequential(self, documents: List[Document]) -> List[Any]:
        """Original sequential processing method for performance comparison."""
        optimal_batch_size = self._calculate_optimal_batch_size(documents)
        all_graph_documents = []
        total_batches = (len(documents) + optimal_batch_size - 1) // optimal_batch_size
        
        print(f"   Processing {len(documents)} emails in {total_batches} batches of {optimal_batch_size}...")
        print("   Using sequential processing (original method)")
        sys.stdout.flush()
        
        for i in range(0, len(documents), optimal_batch_size):
            batch_num = i // optimal_batch_size + 1
            batch_docs = documents[i:i + optimal_batch_size]
            
            batch_start_time = time.time()
            print(f"   📊 Batch {batch_num}/{total_batches}: Processing {len(batch_docs)} emails...")
            sys.stdout.flush()
            
            try:
                batch_graph_docs = self.graph_transformer.convert_to_graph_documents(batch_docs)
                all_graph_documents.extend(batch_graph_docs)
                
                nodes_in_batch = sum(len(doc.nodes) for doc in batch_graph_docs)
                rels_in_batch = sum(len(doc.relationships) for doc in batch_graph_docs)
                
                batch_time = time.time() - batch_start_time
                print(f"   ✅ Batch {batch_num} complete: {nodes_in_batch} nodes, {rels_in_batch} relationships")
                print(f"      ⏱️  Batch processing time: {batch_time:.1f}s")
                sys.stdout.flush()
                
            except Exception as e:
                print(f"   ⚠️  Batch {batch_num} failed: {str(e)}")
                continue
        
        return self._consolidate_graph_documents(all_graph_documents)
    
    def _get_max_workers(self) -> int:
        """Determine optimal number of parallel workers based on configuration and LLM provider."""
        # Use configured value if set, otherwise use provider-specific defaults
        if hasattr(self.settings, 'parallel_workers') and self.settings.parallel_workers > 0:
            return self.settings.parallel_workers
        
        # Fallback to provider-specific defaults (more conservative)
        if self.settings.llm_provider == "anthropic":
            return 2  # Anthropic has stricter rate limits
        elif self.settings.llm_provider == "openai":
            return 3  # OpenAI can handle more concurrent requests
        else:
            return 2  # Default conservative value
    
    def _process_batch_parallel(self, batch_docs: List[Document], batch_num: int) -> List[Any]:
        """Process a single batch with retry logic for parallel execution."""
        max_retries = 2
        
        for attempt in range(max_retries + 1):
            try:
                # Create a fresh graph transformer instance for this thread
                thread_graph_transformer = self._create_thread_safe_transformer()
                
                # Process the batch
                batch_graph_docs = thread_graph_transformer.convert_to_graph_documents(batch_docs)
                
                # Show batch statistics
                nodes_in_batch = sum(len(doc.nodes) for doc in batch_graph_docs)
                rels_in_batch = sum(len(doc.relationships) for doc in batch_graph_docs)
                
                print(f"      📊 Batch {batch_num}: {nodes_in_batch} nodes, {rels_in_batch} relationships")
                return batch_graph_docs
                
            except Exception as e:
                error_msg = str(e)
                if attempt < max_retries:
                    print(f"      ⚠️  Batch {batch_num} attempt {attempt + 1} failed: {error_msg[:50]}...")
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                else:
                    print(f"      ❌ Batch {batch_num} failed after {max_retries + 1} attempts: {error_msg}")
                    # Return empty list instead of raising exception
                    return []
    
    def _create_thread_safe_transformer(self) -> LLMGraphTransformer:
        """Create a thread-safe graph transformer instance."""
        # Create a fresh LLM instance for this thread
        if self.settings.llm_provider == "openai":
            thread_llm = ChatOpenAI(
                model=self.settings.llm_model,
                openai_api_key=self.settings.openai_api_key,
                temperature=0
            )
        elif self.settings.llm_provider == "anthropic":
            if ChatAnthropic is None:
                raise ImportError("langchain-anthropic is required for Anthropic models")
            thread_llm = ChatAnthropic(
                model=self.settings.llm_model,
                anthropic_api_key=self.settings.anthropic_api_key,
                temperature=0,
                max_tokens=4000,
                timeout=120
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {self.settings.llm_provider}")
        
        # Create transformer with same configuration
        return LLMGraphTransformer(
            llm=thread_llm,
            allowed_nodes=self.graph_transformer.allowed_nodes,
            allowed_relationships=self.graph_transformer.allowed_relationships,
            node_properties=[
                # Core properties (required for good extraction)
                "name", "type", "description",
                
                # Email-specific properties
                "email", "sender", "recipient", "subject", "date", "content_summary",
                "message_id", "thread_id", "importance", "category",
                
                # Entity-specific properties
                "title", "role", "position", "location", "address", "domain",
                "company", "organization", "department", "team",
                
                # Context properties
                "mentioned_in", "context", "source", "keywords", "topics", 
                "projects", "activities", "expertise", "responsibilities",
                
                # Communication properties
                "communication_type", "relationship_type", "interaction_count",
                "first_contact", "last_contact", "contact_frequency"
            ],
            relationship_properties=[
                # Core relationship properties
                "confidence", "source", "context", "date", "frequency",
                
                # Communication properties
                "communication_type", "importance", "direction", "subject_context",
                "mentioned_in", "relationship_strength", "first_interaction", "last_interaction",
                
                # Email-specific properties
                "email_subject", "email_date", "thread_id", "message_type"
            ],
            strict_mode=False
        )
    
    def _calculate_optimal_batch_size(self, documents: List[Document]) -> int:
        """Calculate optimal batch size following article guidelines."""
        avg_doc_length = sum(len(doc.page_content) for doc in documents) / len(documents)
        
        # Article recommends smaller batches for longer documents
        if avg_doc_length > 2000:
            return 3  # Small batches for long emails
        elif avg_doc_length > 1000:
            return 5  # Medium batches for medium emails  
        else:
            return 8  # Larger batches for short emails
    
    def _enrich_batch_with_context(self, batch_docs: List[Document], entity_context: Dict) -> List[Document]:
        """Enrich batch with entity context for better extraction consistency."""
        if not any(entity_context.values()):
            return batch_docs  # No context yet
        
        # Add context header to each document (article recommendation)
        context_info = []
        if entity_context["persons"]:
            context_info.append(f"Known persons: {', '.join(list(entity_context['persons'])[:5])}")
        if entity_context["organizations"]:
            context_info.append(f"Known organizations: {', '.join(list(entity_context['organizations'])[:5])}")
        if entity_context["concepts"]:
            context_info.append(f"Known concepts: {', '.join(list(entity_context['concepts'])[:5])}")
        
        if context_info:
            context_header = "\n=== CONTEXT FROM PREVIOUS EMAILS ===\n" + "\n".join(context_info) + "\n"
            
            enriched_docs = []
            for doc in batch_docs:
                enriched_content = context_header + doc.page_content
                enriched_doc = Document(
                    page_content=enriched_content,
                    metadata=doc.metadata
                )
                enriched_docs.append(enriched_doc)
            return enriched_docs
        
        return batch_docs
    
    def _process_batch_with_retry(self, batch_docs: List[Document], batch_num: int) -> List[Any]:
        """Process a batch with robust error handling following article best practices."""
        max_retries = 2
        
        for attempt in range(max_retries + 1):
            try:
                # Pre-processing validation (article recommendation)
                print(f"      🔍 Validating {len(batch_docs)} documents...")
                sys.stdout.flush()
                validated_docs = self._validate_input_documents(batch_docs, batch_num)
                
                # Extract graph using main transformer
                print("      🧠 Sending to Claude for entity extraction...")
                sys.stdout.flush()
                raw_graph_docs = self.graph_transformer.convert_to_graph_documents(validated_docs)
                
                # Post-processing validation (article recommendation)
                print("      ✅ Validating extracted graph data...")
                sys.stdout.flush()
                validated_graph_docs = self._validate_extracted_graphs(raw_graph_docs, batch_num)
                
                return validated_graph_docs
                
            except Exception as e:
                # Categorize error type (article recommendation)
                error_type = self._categorize_error(e)
                
                if attempt < max_retries:
                    print(f"   🔄 Batch {batch_num} attempt {attempt + 1} failed ({error_type}), retrying...")
                    
                    # Apply error-specific recovery strategies (article pattern)
                    if error_type == "token_limit":
                        # Reduce batch size for token limit errors
                        batch_docs = self._reduce_document_content(batch_docs)
                    
                    # Add delay between retries (article recommendation)
                    import time
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
                else:
                    # Final fallback: return partial results if possible (article recommendation)
                    fallback_result = self._attempt_fallback_extraction(batch_docs, batch_num, e)
                    if fallback_result:
                        print(f"   ⚠️  Batch {batch_num} using fallback extraction")
                        return fallback_result
                    
                    # Log detailed error for debugging (article recommendation)
                    print(f"   ❌ Batch {batch_num} failed after {max_retries + 1} attempts: {error_type}")
                    print(f"      Error: {str(e)[:100]}...")
                    raise e
    
    def _validate_input_documents(self, batch_docs: List[Document], batch_num: int) -> List[Document]:
        """Validate input documents following article recommendations."""
        validated_docs = []
        
        for i, doc in enumerate(batch_docs):
            # Check document size (article guideline)
            if len(doc.page_content) > 10000:  # Too large
                print(f"   ⚠️  Doc {i+1} in batch {batch_num} too large, truncating...")
                truncated_content = doc.page_content[:8000] + "\n[Content truncated for processing]"
                doc = Document(page_content=truncated_content, metadata=doc.metadata)
            
            # Check for minimum content (article guideline)
            if len(doc.page_content.strip()) < 50:  # Too small
                print(f"   ⚠️  Doc {i+1} in batch {batch_num} too short, skipping...")
                continue
            
            validated_docs.append(doc)
        
        if not validated_docs:
            raise ValueError(f"No valid documents remaining in batch {batch_num}")
        
        return validated_docs
    
    def _validate_extracted_graphs(self, raw_graph_docs: List[Any], batch_num: int) -> List[Any]:
        """Validate extracted graphs following article schema requirements."""
        validated_graphs = []
        
        for i, graph_doc in enumerate(raw_graph_docs):
            # Check if graph has minimum viable content (article recommendation)
            if not graph_doc.nodes and not graph_doc.relationships:
                print(f"   ⚠️  Graph {i+1} in batch {batch_num} empty, skipping...")
                continue
            
            # Validate node types (article requirement)
            valid_nodes = []
            for node in graph_doc.nodes:
                if hasattr(node, 'type') and node.type in ["Person", "Organization", "Event", "Location", "Concept", "Document"]:
                    valid_nodes.append(node)
                else:
                    print(f"   ⚠️  Invalid node type '{getattr(node, 'type', 'unknown')}' in batch {batch_num}")
            
            # Validate relationships (article requirement)
            valid_relationships = []
            for rel in graph_doc.relationships:
                if (hasattr(rel, 'source') and hasattr(rel, 'target') and 
                    hasattr(rel, 'type') and rel.type):
                    valid_relationships.append(rel)
                else:
                    print(f"   ⚠️  Invalid relationship in batch {batch_num}")
            
            # Create validated graph document
            if valid_nodes or valid_relationships:
                graph_doc.nodes = valid_nodes
                graph_doc.relationships = valid_relationships
                validated_graphs.append(graph_doc)
        
        return validated_graphs
    
    def _categorize_error(self, error: Exception) -> str:
        """Categorize error types for appropriate handling (article pattern)."""
        error_str = str(error).lower()
        
        if "token" in error_str or "max_tokens" in error_str:
            return "token_limit"
        elif "timeout" in error_str or "time" in error_str:
            return "timeout"
        elif "validation" in error_str or "pydantic" in error_str:
            return "validation_error"
        elif "rate" in error_str or "limit" in error_str:
            return "rate_limit"
        elif "connection" in error_str or "network" in error_str:
            return "network_error"
        else:
            return "unknown_error"
    
    def _reduce_document_content(self, batch_docs: List[Document]) -> List[Document]:
        """Reduce document content to handle token limits (article strategy)."""
        reduced_docs = []
        
        for doc in batch_docs:
            # Reduce content by focusing on key sections
            content = doc.page_content
            if len(content) > 1500:
                # Keep header and first portion of content
                lines = content.split('\n')
                header_lines = [line for line in lines[:10] if '===' in line or 'SUBJECT:' in line or 'FROM:' in line]
                content_lines = [line for line in lines if line.strip() and '===' not in line][:20]
                
                reduced_content = '\n'.join(header_lines + content_lines)
                doc = Document(page_content=reduced_content, metadata=doc.metadata)
            
            reduced_docs.append(doc)
        
        return reduced_docs
    
    def _attempt_fallback_extraction(self, batch_docs: List[Document], batch_num: int, original_error: Exception) -> List[Any]:
        """Attempt fallback extraction strategy (article recommendation)."""
        try:
            print(f"   🔄 Attempting simplified extraction for batch {batch_num} (original error: {type(original_error).__name__})...")
            
            # Create simplified transformer for fallback
            fallback_transformer = LLMGraphTransformer(
                llm=self.llm,
                allowed_nodes=["Person", "Organization"],  # Simplified schema
                allowed_relationships=[("Person", "WORKS_AT", "Organization")],  # Minimal relationships
                strict_mode=False,
                node_properties=False,
                relationship_properties=False
            )
            
            # Try with reduced documents
            reduced_docs = self._reduce_document_content(batch_docs)
            return fallback_transformer.convert_to_graph_documents(reduced_docs[:2])  # Only first 2 docs
            
        except Exception as fallback_error:
            print(f"   ❌ Fallback extraction also failed: {str(fallback_error)[:50]}...")
            return None
    
    def query_graph(self, query: str) -> List[Dict[str, Any]]:
        """Query the knowledge graph."""
        return self.neo4j_manager.query_graph(query)
    
    def get_person_emails(self, person_name: str) -> List[Dict[str, Any]]:
        """Get all emails from/to a specific person."""
        return self.neo4j_manager.get_person_emails(person_name)
    
    def get_organization_contacts(self, org_name: str) -> List[Dict[str, Any]]:
        """Get all people associated with an organization."""
        return self.neo4j_manager.get_organization_contacts(org_name)
    
    def get_topic_emails(self, topic: str) -> List[Dict[str, Any]]:
        """Get all emails related to a specific topic."""
        return self.neo4j_manager.get_topic_emails(topic)
    
    def get_graph_statistics(self) -> Dict[str, int]:
        """Get statistics about the current graph."""
        return self.neo4j_manager.get_statistics()
    
    def clear_graph(self) -> None:
        """Clear all data from the graph."""
        self.neo4j_manager.clear_database()
    
    def process_single_email(self, message_id: str) -> Dict[str, Any]:
        """Process a single email and add it to the graph."""
        # This would require modifying GmailClient to fetch single email
        # For now, this is a placeholder
        return {"status": "not_implemented", "message": "Single email processing not yet implemented", "message_id": message_id}
    
    def _update_entity_context(self, batch_graph_docs: List[Any], entity_context: Dict) -> None:
        """Update entity context from batch results (article recommendation)."""
        for graph_doc in batch_graph_docs:
            for node in graph_doc.nodes:
                if node.type == "Person":
                    entity_context["persons"].add(node.id)
                elif node.type == "Organization":
                    entity_context["organizations"].add(node.id)
                elif node.type in ["Concept", "Event"]:
                    entity_context["concepts"].add(node.id)
    
    def _count_unique_entities(self, batch_graph_docs: List[Any]) -> str:
        """Count unique entities in batch for progress reporting."""
        entity_counts = {"Person": set(), "Organization": set(), "Event": set(), "Concept": set()}
        
        for graph_doc in batch_graph_docs:
            for node in graph_doc.nodes:
                if node.type in entity_counts:
                    entity_counts[node.type].add(node.id)
        
        return ", ".join([f"{k}: {len(v)}" for k, v in entity_counts.items() if v])
    
    def _consolidate_graph_documents(self, all_graph_documents: List[Any]) -> List[Any]:
        """Consolidate graph documents following article recommendations."""
        if not all_graph_documents:
            return []
        
        # Article recommends entity deduplication and relationship consolidation
        print(f"   Deduplicating entities across {len(all_graph_documents)} documents...")
        
        # For now, return as-is (full consolidation would require more complex logic)
        # This is where you'd implement entity resolution and relationship merging
        return all_graph_documents
