#!/usr/bin/env python3
"""
Example usage of Gmail Knowledge Graph Builder.

This script demonstrates how to:
1. Build a knowledge graph from recent emails
2. Query the graph for insights
3. Get statistics about the graph
"""

import os
from src import GmailGraphBuilder


def main():
    """Main example function."""
    print("🚀 Gmail Knowledge Graph Builder Example")
    print("=" * 50)
    
    # Initialize the builder
    try:
        builder = GmailGraphBuilder()
        print("✅ Successfully initialized GmailGraphBuilder")
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        print("Please check your environment variables in .env file")
        return
    
    # Build graph from recent emails (last 7 days, max 10 emails for demo)
    print("\n📧 Building knowledge graph from recent emails...")
    try:
        result = builder.build_graph_from_recent_emails(days=7, max_emails=10)
        print(f"✅ Graph building completed: {result}")
    except Exception as e:
        print(f"❌ Failed to build graph: {e}")
        return
    
    # Get graph statistics
    print("\n📊 Graph Statistics:")
    try:
        stats = builder.get_graph_statistics()
        for key, value in stats.items():
            print(f"  {key}: {value}")
    except Exception as e:
        print(f"❌ Failed to get statistics: {e}")
    
    # Example queries
    print("\n🔍 Example Queries:")
    
    # Query 1: Get all people in the graph
    try:
        people_query = "MATCH (p:Person) RETURN p.id as name LIMIT 5"
        people = builder.query_graph(people_query)
        print(f"  People found: {len(people)}")
        for person in people:
            print(f"    - {person['name']}")
    except Exception as e:
        print(f"❌ Query failed: {e}")
    
    # Query 2: Get all organizations
    try:
        org_query = "MATCH (o:Organization) RETURN o.id as name LIMIT 5"
        orgs = builder.query_graph(org_query)
        print(f"  Organizations found: {len(orgs)}")
        for org in orgs:
            print(f"    - {org['name']}")
    except Exception as e:
        print(f"❌ Query failed: {e}")
    
    # Query 3: Get email relationships
    try:
        email_query = """
        MATCH (p:Person)-[r]->(e:Email)
        RETURN p.id as person, type(r) as relationship, e.subject as subject
        LIMIT 5
        """
        emails = builder.query_graph(email_query)
        print(f"  Email relationships found: {len(emails)}")
        for email in emails:
            print(f"    - {email['person']} {email['relationship']} '{email['subject']}'")
    except Exception as e:
        print(f"❌ Query failed: {e}")
    
    print("\n🎉 Example completed!")


if __name__ == "__main__":
    main()
