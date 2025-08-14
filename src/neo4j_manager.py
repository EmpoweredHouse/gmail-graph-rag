"""
Neo4j database manager for storing and querying the knowledge graph.
"""

from typing import List, Dict, Any, Optional
from langchain_community.graphs import Neo4jGraph
from typing import List, Dict, Any

from .config import get_settings


class Neo4jManager:
    """Manager for Neo4j graph database operations."""
    
    def __init__(self):
        self.settings = get_settings()
        self.graph = self._connect()
    
    def _connect(self) -> Neo4jGraph:
        """Connect to Neo4j database."""
        return Neo4jGraph(
            url=self.settings.neo4j_uri,
            username=self.settings.neo4j_username,
            password=self.settings.neo4j_password,
            refresh_schema=False
        )
    
    def add_graph_documents(self, documents: List[Any], 
                           include_source: bool = True) -> None:
        """Add graph documents to Neo4j."""
        try:
            self.graph.add_graph_documents(
                documents, 
                include_source=include_source,
                baseEntityLabel=True
            )
            print(f"Added {len(documents)} graph documents to Neo4j")
        except Exception as e:
            print(f"Error adding documents to Neo4j: {e}")
    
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
        return self.query_graph(query, {"email_id": email_id})
    
    def get_person_emails(self, person_name: str) -> List[Dict[str, Any]]:
        """Get all emails from/to a specific person."""
        query = """
        MATCH (p:Person {id: $person_name})
        OPTIONAL MATCH (p)-[:SENT_TO]->(e:Email)
        OPTIONAL MATCH (e:Email)-[:RECEIVED_FROM]->(p)
        RETURN DISTINCT e
        """
        return self.query_graph(query, {"person_name": person_name})
    
    def get_organization_contacts(self, org_name: str) -> List[Dict[str, Any]]:
        """Get all people associated with an organization."""
        query = """
        MATCH (p:Person)-[:WORKS_AT]->(o:Organization {id: $org_name})
        RETURN p, o
        """
        return self.query_graph(query, {"org_name": org_name})
    
    def get_topic_emails(self, topic: str) -> List[Dict[str, Any]]:
        """Get all emails related to a specific topic."""
        query = """
        MATCH (e:Email)-[:RELATED_TO]->(t:Topic {id: $topic})
        RETURN e, t
        """
        return self.query_graph(query, {"topic": topic})
    
    def clear_database(self) -> None:
        """Clear all data from the database."""
        query = "MATCH (n) DETACH DELETE n"
        self.query_graph(query)
        print("Database cleared")
    
    def get_statistics(self) -> Dict[str, int]:
        """Get basic statistics about the graph."""
        stats = {}
        
        # Count nodes by type
        node_query = """
        MATCH (n)
        RETURN labels(n)[0] as type, count(n) as count
        """
        node_results = self.query_graph(node_query)
        for result in node_results:
            stats[f"{result['type']}_nodes"] = result['count']
        
        # Count relationships by type
        rel_query = """
        MATCH ()-[r]->()
        RETURN type(r) as type, count(r) as count
        """
        rel_results = self.query_graph(rel_query)
        for result in rel_results:
            stats[f"{result['type']}_relationships"] = result['count']
        
        return stats
