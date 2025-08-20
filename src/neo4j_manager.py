"""
Neo4j database manager for storing and querying the knowledge graph.
"""

from typing import List, Dict, Any, Optional

try:
    from langchain_neo4j import Neo4jGraph
except ImportError:
    # Fallback to community version if new package not available
    from langchain_community.graphs import Neo4jGraph

from .config import get_settings


class Neo4jManager:
    """Manager for Neo4j graph database operations."""
    
    def __init__(self):
        self.settings = get_settings()
        self.graph = self._connect()
    
    def _connect(self) -> Neo4jGraph:
        """Connect to Neo4j database."""
        try:
            # Try with enhanced_schema=False to avoid APOC dependencies
            return Neo4jGraph(
                url=self.settings.neo4j_uri,
                username=self.settings.neo4j_username,
                password=self.settings.neo4j_password,
                database=self.settings.neo4j_database,
                refresh_schema=False,
                enhanced_schema=False  # Disable APOC-dependent features
            )
        except TypeError:
            # Fallback for older versions that don't have enhanced_schema parameter
            return Neo4jGraph(
                url=self.settings.neo4j_uri,
                username=self.settings.neo4j_username,
                password=self.settings.neo4j_password,
                database=self.settings.neo4j_database,
                refresh_schema=False
            )
    
    def test_connection(self) -> bool:
        """Test Neo4j connection and ability to write data."""
        try:
            print(f"🔍 Testing Neo4j connection to database '{self.settings.neo4j_database}'...")
            
            # Test basic connectivity
            test_query = "RETURN 1 as test"
            result = self.query_graph(test_query)
            if not result or result[0]['test'] != 1:
                print("❌ Basic connectivity test failed")
                return False
            print("✅ Basic connectivity successful")
            
            # Test write permissions
            print("🔍 Testing write permissions...")
            create_query = "CREATE (test:TestNode {id: 'connection_test', created: timestamp()}) RETURN test"
            create_result = self.query_graph(create_query)
            if not create_result:
                print("❌ Write test failed - no result")
                return False
            print("✅ Write test successful")
            
            # Test read back
            read_query = "MATCH (test:TestNode {id: 'connection_test'}) RETURN test"
            read_result = self.query_graph(read_query)
            if not read_result:
                print("❌ Read back test failed")
                return False
            print("✅ Read back test successful")
            
            # Clean up test node
            cleanup_query = "MATCH (test:TestNode {id: 'connection_test'}) DELETE test"
            self.query_graph(cleanup_query)
            print("✅ Test cleanup completed")
            
            return True
            
        except Exception as e:
            print(f"❌ Connection test failed: {e}")
            return False
    
    def add_graph_documents(self, documents: List[Any], 
                           include_source: bool = True) -> None:
        """Add graph documents to Neo4j with direct storage (no APOC dependencies)."""
        if not documents:
            print("No documents to add to Neo4j")
            return
            
        print(f"📊 Storing {len(documents)} graph documents to Neo4j...")
        
        # Use direct storage method instead of langchain's add_graph_documents 
        # to avoid APOC procedure dependencies
        total_nodes_created = 0
        total_rels_created = 0
        
        for doc_num, doc in enumerate(documents):
            try:
                print(f"   📝 Document {doc_num + 1}/{len(documents)}: Processing...")
                
                nodes = getattr(doc, 'nodes', [])
                relationships = getattr(doc, 'relationships', [])
                
                print(f"      🔍 Document has {len(nodes)} nodes, {len(relationships)} relationships")
                
                if not nodes and not relationships:
                    print(f"      ⚠️  Document empty, skipping...")
                    continue
                
                # Store nodes using direct Cypher queries
                nodes_created = self._store_nodes_directly(nodes, doc_num + 1)
                total_nodes_created += nodes_created
                
                # Store relationships using direct Cypher queries  
                rels_created = self._store_relationships_directly(relationships, doc_num + 1)
                total_rels_created += rels_created
                
                print(f"   ✅ Document {doc_num + 1} stored: {nodes_created} nodes, {rels_created} relationships")
                
            except Exception as e:
                print(f"   ❌ Document {doc_num + 1} failed: {str(e)[:100]}...")
                continue
        
        print(f"✅ Completed storing all documents: {total_nodes_created} nodes, {total_rels_created} relationships")
        
        # Verify final storage
        try:
            verify_query = "MATCH (n) RETURN count(n) as total_nodes"
            result = self.query_graph(verify_query)
            final_count = result[0]['total_nodes'] if result else 0
            print(f"📊 Final verification: Neo4j contains {final_count} total nodes")
        except Exception as e:
            print(f"⚠️  Could not verify final count: {e}")
    
    def add_graph_documents_with_content(self, documents: List[Any], original_documents: List[Any]) -> None:
        """Add graph documents to Neo4j with email content and source tracking."""
        if not documents:
            print("No documents to add to Neo4j")
            return
            
        print(f"📊 Storing {len(documents)} graph documents to Neo4j with email content...")
        
        # Create a mapping from document metadata to original email content
        email_content_map = {}
        for doc in original_documents:
            if hasattr(doc, 'metadata') and 'email_id' in doc.metadata:
                email_id = doc.metadata['email_id']
                email_content_map[email_id] = {
                    'body': doc.page_content,  # Full formatted email content
                    'subject': doc.metadata.get('subject', ''),
                    'sender': doc.metadata.get('sender', ''),
                    'recipient': doc.metadata.get('recipient', ''),
                    'date': doc.metadata.get('date', ''),
                    'thread_id': doc.metadata.get('thread_id', '')
                }
        
        # Use direct storage method instead of langchain's add_graph_documents 
        # to avoid APOC procedure dependencies
        total_nodes_created = 0
        total_rels_created = 0
        
        for doc_num, doc in enumerate(documents):
            try:
                print(f"   📝 Document {doc_num + 1}/{len(documents)}: Processing...")
                
                nodes = getattr(doc, 'nodes', [])
                relationships = getattr(doc, 'relationships', [])
                
                print(f"      🔍 Document has {len(nodes)} nodes, {len(relationships)} relationships")
                
                if not nodes and not relationships:
                    print(f"      ⚠️  Document empty, skipping...")
                    continue
                
                # Store nodes with email content and source tracking
                nodes_created = self._store_nodes_with_content(nodes, doc_num + 1, email_content_map)
                total_nodes_created += nodes_created
                
                # Store relationships with source tracking
                rels_created = self._store_relationships_with_source(relationships, doc_num + 1, email_content_map)
                total_rels_created += rels_created
                
                print(f"   ✅ Document {doc_num + 1} stored: {nodes_created} nodes, {rels_created} relationships")
                
            except Exception as e:
                print(f"   ❌ Document {doc_num + 1} failed: {str(e)[:100]}...")
                continue
        
        print(f"📊 Storage completed: {total_nodes_created} nodes, {total_rels_created} relationships")
        
        # Final verification
        try:
            verify_query = "MATCH (n) RETURN count(n) as total_nodes"
            result = self.query_graph(verify_query)
            final_count = result[0]['total_nodes'] if result else 0
            print(f"📊 Final verification: Neo4j contains {final_count} total nodes")
        except Exception as e:
            print(f"⚠️  Could not verify final count: {e}")
    
    def _store_nodes_directly(self, nodes: List[Any], doc_num: int) -> int:
        """Store nodes directly using Cypher queries to avoid APOC."""
        nodes_created = 0
        
        for node in nodes:
            try:
                # Extract node properties
                node_id = getattr(node, 'id', f'unknown_{nodes_created}')
                node_type = getattr(node, 'type', 'Unknown')
                
                # Get node properties/attributes
                node_props = {}
                if hasattr(node, 'properties'):
                    node_props.update(node.properties)
                
                # Add basic properties
                node_props['id'] = node_id
                node_props['type'] = node_type
                
                # Build property string for Cypher query
                prop_strings = []
                for key, value in node_props.items():
                    if value is not None:
                        # Escape string values and handle different types
                        if isinstance(value, str):
                            escaped_value = value.replace("'", "\\'").replace('"', '\\"')
                            prop_strings.append(f"{key}: '{escaped_value}'")
                        elif isinstance(value, (int, float, bool)):
                            prop_strings.append(f"{key}: {value}")
                        else:
                            # Convert other types to strings
                            escaped_value = str(value).replace("'", "\\'").replace('"', '\\"')
                            prop_strings.append(f"{key}: '{escaped_value}'")
                
                properties_str = "{" + ", ".join(prop_strings) + "}"
                
                # Create node with dynamic label
                create_query = f"""
                MERGE (n:{node_type} {{id: '{node_id}'}})
                SET n = {properties_str}
                RETURN n
                """
                
                result = self.query_graph(create_query)
                if result:
                    nodes_created += 1
                    
            except Exception as e:
                print(f"      ⚠️  Failed to create node {getattr(node, 'id', 'unknown')}: {str(e)[:50]}...")
                continue
        
        return nodes_created
    
    def _store_relationships_directly(self, relationships: List[Any], doc_num: int) -> int:
        """Store relationships directly using Cypher queries to avoid APOC."""
        rels_created = 0
        
        for rel in relationships:
            try:
                # Extract relationship properties
                source_id = getattr(rel.source, 'id', None) if hasattr(rel, 'source') else None
                target_id = getattr(rel.target, 'id', None) if hasattr(rel, 'target') else None
                rel_type = getattr(rel, 'type', 'RELATED_TO')
                
                if not source_id or not target_id:
                    print(f"      ⚠️  Relationship missing source/target IDs, skipping...")
                    continue
                
                # Get relationship properties
                rel_props = {}
                if hasattr(rel, 'properties'):
                    rel_props.update(rel.properties)
                
                # Build properties string
                if rel_props:
                    prop_strings = []
                    for key, value in rel_props.items():
                        if value is not None:
                            if isinstance(value, str):
                                escaped_value = value.replace("'", "\\'").replace('"', '\\"')
                                prop_strings.append(f"{key}: '{escaped_value}'")
                            elif isinstance(value, (int, float, bool)):
                                prop_strings.append(f"{key}: {value}")
                            else:
                                escaped_value = str(value).replace("'", "\\'").replace('"', '\\"')
                                prop_strings.append(f"{key}: '{escaped_value}'")
                    
                    properties_str = "{" + ", ".join(prop_strings) + "}"
                else:
                    properties_str = ""
                
                # Create relationship
                create_rel_query = f"""
                MATCH (source {{id: '{source_id}'}})
                MATCH (target {{id: '{target_id}'}})
                MERGE (source)-[r:{rel_type}]->(target)
                """ + (f"SET r = {properties_str}" if properties_str else "") + """
                RETURN r
                """
                
                result = self.query_graph(create_rel_query)
                if result:
                    rels_created += 1
                    
            except Exception as e:
                print(f"      ⚠️  Failed to create relationship: {str(e)[:50]}...")
                continue
        
        return rels_created
    
    def _store_nodes_with_content(self, nodes: List[Any], doc_num: int, email_content_map: Dict) -> int:
        """Store nodes with email content and source tracking."""
        nodes_created = 0
        
        for node in nodes:
            try:
                # Extract node properties
                node_id = getattr(node, 'id', f'unknown_{nodes_created}')
                node_type = getattr(node, 'type', 'Unknown')
                
                # Get node properties/attributes
                node_props = {}
                if hasattr(node, 'properties'):
                    node_props.update(node.properties)
                
                # Add basic properties
                node_props['id'] = node_id
                node_props['type'] = node_type
                
                # Add email content for Email nodes
                if node_type == "Email":
                    # Try to find email content from various possible IDs
                    email_content = None
                    for possible_id in [node_id, node_props.get('message_id'), node_props.get('email_id')]:
                        if possible_id and possible_id in email_content_map:
                            email_content = email_content_map[possible_id]
                            break
                    
                    if email_content:
                        # Store the full email content
                        node_props['body'] = email_content['body']
                        node_props['source_subject'] = email_content['subject']
                        node_props['source_sender'] = email_content['sender']
                        node_props['source_recipient'] = email_content['recipient']
                        node_props['source_date'] = email_content['date']
                        node_props['source_thread_id'] = email_content['thread_id']
                        print(f"      📧 Added email content for {node_id}")
                    else:
                        print(f"      ⚠️  Could not find email content for {node_id}")
                
                # Add source tracking for all nodes
                if hasattr(node, 'properties') and 'message_id' in node.properties:
                    node_props['source_email_id'] = node.properties['message_id']
                
                # Build property string for Cypher query
                prop_strings = []
                for key, value in node_props.items():
                    if value is not None:
                        # Escape string values and handle different types
                        if isinstance(value, str):
                            # Truncate very long strings to avoid Neo4j limits
                            if len(value) > 10000:
                                value = value[:10000] + "... [truncated]"
                            escaped_value = value.replace("'", "\\'").replace('"', '\\"')
                            prop_strings.append(f"{key}: '{escaped_value}'")
                        elif isinstance(value, (int, float, bool)):
                            prop_strings.append(f"{key}: {value}")
                        else:
                            # Convert other types to strings
                            escaped_value = str(value).replace("'", "\\'").replace('"', '\\"')
                            prop_strings.append(f"{key}: '{escaped_value}'")
                
                properties_str = "{" + ", ".join(prop_strings) + "}"
                
                # Create node with dynamic label
                create_query = f"""
                MERGE (n:{node_type} {{id: '{node_id}'}})
                SET n = {properties_str}
                RETURN n
                """
                
                result = self.query_graph(create_query)
                if result:
                    nodes_created += 1
                    
            except Exception as e:
                print(f"      ⚠️  Failed to create node {getattr(node, 'id', 'unknown')}: {str(e)[:50]}...")
                continue
        
        return nodes_created
    
    def _store_relationships_with_source(self, relationships: List[Any], doc_num: int, email_content_map: Dict) -> int:
        """Store relationships with source tracking."""
        rels_created = 0
        
        for rel in relationships:
            try:
                # Extract relationship properties
                source_id = getattr(rel.source, 'id', None) if hasattr(rel, 'source') else None
                target_id = getattr(rel.target, 'id', None) if hasattr(rel, 'target') else None
                rel_type = getattr(rel, 'type', 'RELATED_TO')
                
                if not source_id or not target_id:
                    print(f"      ⚠️  Relationship missing source/target IDs, skipping...")
                    continue
                
                # Get relationship properties
                rel_props = {}
                if hasattr(rel, 'properties'):
                    rel_props.update(rel.properties)
                
                # Add source tracking to relationship
                if hasattr(rel.source, 'properties') and 'message_id' in rel.source.properties:
                    rel_props['source_email_id'] = rel.source.properties['message_id']
                
                # Build properties string
                if rel_props:
                    prop_strings = []
                    for key, value in rel_props.items():
                        if value is not None:
                            if isinstance(value, str):
                                escaped_value = value.replace("'", "\\'").replace('"', '\\"')
                                prop_strings.append(f"{key}: '{escaped_value}'")
                            elif isinstance(value, (int, float, bool)):
                                prop_strings.append(f"{key}: {value}")
                            else:
                                escaped_value = str(value).replace("'", "\\'").replace('"', '\\"')
                                prop_strings.append(f"{key}: '{escaped_value}'")
                    
                    properties_str = "{" + ", ".join(prop_strings) + "}"
                else:
                    properties_str = ""
                
                # Create relationship
                create_rel_query = f"""
                MATCH (source {{id: '{source_id}'}})
                MATCH (target {{id: '{target_id}'}})
                MERGE (source)-[r:{rel_type}]->(target)
                """ + (f"SET r = {properties_str}" if properties_str else "") + """
                RETURN r
                """
                
                result = self.query_graph(create_rel_query)
                if result:
                    rels_created += 1
                    
            except Exception as e:
                print(f"      ⚠️  Failed to create relationship: {str(e)[:50]}...")
                continue
        
        return rels_created
    
    def query_graph(self, query: str) -> List[Dict[str, Any]]:
        """Execute Cypher query on the graph."""
        try:
            result = self.graph.query(query)
            return result
        except Exception as e:
            print(f"Error executing query: {e}")
            return []
    
    def get_email_entities(self, email_id: str) -> List[Dict[str, Any]]:
        """Get all entities related to a specific email."""
        query = """
        MATCH (e:Email {id: $email_id})
        OPTIONAL MATCH (e)-[r]-(related)
        RETURN e, r, related
        """
        return self.query_graph(query)
    
    def get_person_emails(self, person_name: str) -> List[Dict[str, Any]]:
        """Get all emails from/to a specific person."""
        query = f"""
        MATCH (p:Person {{id: '{person_name}'}})
        OPTIONAL MATCH (p)-[:SENT_TO]->(e:Email)
        OPTIONAL MATCH (e:Email)-[:RECEIVED_FROM]->(p)
        RETURN DISTINCT e
        """
        return self.query_graph(query)
    
    def get_organization_contacts(self, org_name: str) -> List[Dict[str, Any]]:
        """Get all people associated with an organization."""
        query = f"""
        MATCH (p:Person)-[:WORKS_AT]->(o:Organization {{id: '{org_name}'}})
        RETURN p, o
        """
        return self.query_graph(query)
    
    def get_topic_emails(self, topic: str) -> List[Dict[str, Any]]:
        """Get all emails related to a specific topic."""
        query = f"""
        MATCH (e:Email)-[:RELATED_TO]->(t:Topic {{id: '{topic}'}})
        RETURN e, t
        """
        return self.query_graph(query)
    
    def clear_database(self) -> None:
        """Clear all data from the database."""
        query = "MATCH (n) DETACH DELETE n"
        self.query_graph(query)
        print("Database cleared")
    
    def get_statistics(self) -> Dict[str, int]:
        """Get basic statistics about the graph without using APOC procedures."""
        stats = {}
        
        try:
            print("📊 Collecting graph statistics...")
            
            # Count nodes by type (avoid APOC)
            node_query = """
            MATCH (n)
            RETURN DISTINCT labels(n)[0] as type, count(n) as count
            ORDER BY count DESC
            """
            node_results = self.query_graph(node_query)
            for result in node_results:
                if result.get('type') and result.get('count'):
                    stats[f"{result['type']}_nodes"] = result['count']
            
            # Count relationships by type (avoid APOC)
            rel_query = """
            MATCH ()-[r]->()
            RETURN DISTINCT type(r) as type, count(r) as count
            ORDER BY count DESC
            """
            rel_results = self.query_graph(rel_query)
            for result in rel_results:
                if result.get('type') and result.get('count'):
                    stats[f"{result['type']}_relationships"] = result['count']
            
            if not stats:
                print("⚠️  No statistics found - checking if graph has any data...")
                # Basic existence check
                basic_query = "MATCH (n) RETURN count(n) as total_nodes"
                basic_result = self.query_graph(basic_query)
                print(f"🔍 Debug: Basic query result: {basic_result}")
                
                if basic_result and len(basic_result) > 0 and basic_result[0].get('total_nodes', 0) > 0:
                    stats['total_nodes'] = basic_result[0]['total_nodes']
                    stats['note'] = 'Basic count only due to schema access limitations'
                    
                    # Try to get some sample data
                    sample_query = "MATCH (n) RETURN labels(n) as labels, n.id as id LIMIT 5"
                    sample_result = self.query_graph(sample_query)
                    print(f"🔍 Debug: Sample nodes: {sample_result}")
                else:
                    print("🔍 Debug: Database appears to be empty")
            
            return stats
            
        except Exception as e:
            print(f"⚠️  Could not retrieve full statistics: {e}")
            # Return basic count if detailed stats fail
            try:
                basic_query = "MATCH (n) RETURN count(n) as nodes"
                basic_result = self.query_graph(basic_query)
                return {"total_nodes": basic_result[0]['nodes']} if basic_result else {}
            except Exception:
                return {"error": "Could not retrieve statistics"}
