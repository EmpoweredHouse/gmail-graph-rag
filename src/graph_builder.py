"""
Main graph builder that integrates Gmail, LLM Graph Transformer, and Neo4j.
"""

from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_experimental.graph_transformers.llm import LLMGraphTransformer
from langchain.schema import Document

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
        self.llm = self._setup_llm()
        self.graph_transformer = self._setup_graph_transformer()
    
    def _setup_llm(self) -> ChatOpenAI:
        """Setup the LLM for graph extraction."""
        return ChatOpenAI(
            model=self.settings.llm_model,
            openai_api_key=self.settings.openai_api_key,
            temperature=0
        )
    
    def _setup_graph_transformer(self) -> LLMGraphTransformer:
        """Setup the LLM Graph Transformer with email-specific schema."""
        # Define allowed node types
        allowed_nodes = [
            "Person", 
            "Organization", 
            "Topic", 
            "Email", 
            "Date"
        ]
        
        # Define allowed relationship types
        allowed_relationships = [
            ("Person", "SENT_TO", "Email"),
            ("Email", "RECEIVED_FROM", "Person"),
            ("Email", "MENTIONS", "Person"),
            ("Email", "MENTIONS", "Organization"),
            ("Email", "RELATED_TO", "Topic"),
            ("Email", "SENT_ON", "Date"),
            ("Person", "WORKS_AT", "Organization")
        ]
        
        return LLMGraphTransformer(
            llm=self.llm,
            allowed_nodes=allowed_nodes,
            allowed_relationships=allowed_relationships,
            node_properties=True,
            relationship_properties=True,
            strict_mode=True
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
        
        # Extract graph using LLM Graph Transformer
        print("Extracting graph entities and relationships...")
        graph_documents = self.graph_transformer.convert_to_graph_documents(documents)
        print(f"Extracted {len(graph_documents)} graph documents")
        
        # Store in Neo4j
        print("Storing graph in Neo4j...")
        self.neo4j_manager.add_graph_documents(graph_documents)
        
        # Get statistics
        stats = self.neo4j_manager.get_statistics()
        
        return {
            "emails_processed": len(emails),
            "graph_documents": len(graph_documents),
            "statistics": stats
        }
    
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
    
    def process_single_email(self, email_id: str) -> Dict[str, Any]:
        """Process a single email and add it to the graph."""
        # This would require modifying GmailClient to fetch single email
        # For now, this is a placeholder
        pass
