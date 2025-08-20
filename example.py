#!/usr/bin/env python3
"""
Example usage of Gmail Knowledge Graph Builder.

This script demonstrates how to:
1. Build a knowledge graph from recent emails
2. Query the graph for insights
3. Get statistics about the graph

This is a simplified demo version. For full pipeline, use:
    uv run python scripts/phase1_gmail_to_neo4j.py
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / 'src'))

try:
    from src import GmailGraphBuilder, get_settings
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you've run 'uv sync' to install dependencies")
    sys.exit(1)


def main():
    """Main example function."""
    print("🚀 Gmail Knowledge Graph Builder - Quick Demo")
    print("=" * 55)
    print("📝 For full pipeline with progress tracking, run:")
    print("   uv run python scripts/phase1_gmail_to_neo4j.py")
    print("=" * 55)
    
    # Check environment first
    try:
        settings = get_settings()
        if (settings.gmail_client_id == "test" or 
            settings.neo4j_password == "test" or 
            settings.openai_api_key == "test"):
            print("❌ Environment not configured properly")
            print("   Copy .env.example to .env and add your credentials")
            return
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return
    
    # Initialize the builder
    try:
        builder = GmailGraphBuilder()
        print("✅ Successfully initialized GmailGraphBuilder")
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        print("   Check your .env configuration and services (Neo4j, Gmail API)")
        return
    
    # Build graph from recent emails (last 7 days, max 5 emails for demo)
    print("\n📧 Building knowledge graph from recent emails...")
    print("   (Processing 5 emails max for quick demo)")
    try:
        result = builder.build_graph_from_recent_emails(days=7, max_emails=5)
        if 'error' in result:
            print(f"⚠️  {result['error']}")
            return
        print("✅ Graph building completed!")
        print(f"   Emails processed: {result.get('emails_processed', 0)}")
        print(f"   Graph documents: {result.get('graph_documents', 0)}")
    except Exception as e:
        print(f"❌ Failed to build graph: {e}")
        return
    
    # Get graph statistics
    print("\n📊 Graph Statistics:")
    try:
        stats = builder.get_graph_statistics()
        if not stats:
            print("   No data found in graph")
        else:
            for key, value in stats.items():
                entity_type = key.replace("_nodes", "").replace("_relationships", "")
                node_or_rel = "nodes" if "_nodes" in key else "relationships" 
                print(f"   {entity_type.title()} {node_or_rel}: {value}")
    except Exception as e:
        print(f"❌ Failed to get statistics: {e}")
    
    # Example queries
    print("\n🔍 Example Queries:")
    
    # Query 1: Get all people in the graph
    try:
        people_query = "MATCH (p:Person) RETURN p.id as name LIMIT 5"
        people = builder.query_graph(people_query)
        print(f"   People found: {len(people)}")
        for person in people[:3]:  # Show max 3 for clean output
            if 'name' in person and person['name']:
                print(f"     - {person['name']}")
    except Exception as e:
        print(f"   ❌ People query failed: {e}")
    
    # Query 2: Get all organizations
    try:
        org_query = "MATCH (o:Organization) RETURN o.id as name LIMIT 5"
        orgs = builder.query_graph(org_query)
        print(f"   Organizations found: {len(orgs)}")
        for org in orgs[:3]:  # Show max 3 for clean output
            if 'name' in org and org['name']:
                print(f"     - {org['name']}")
    except Exception as e:
        print(f"   ❌ Organization query failed: {e}")
    
    # Query 3: Get total counts
    try:
        count_query = """
        MATCH (n)
        RETURN labels(n)[0] as type, count(n) as count
        ORDER BY count DESC
        """
        counts = builder.query_graph(count_query)
        print("   Node type summary:")
        for item in counts:
            if 'type' in item and 'count' in item:
                print(f"     - {item['type']}: {item['count']}")
    except Exception as e:
        print(f"   ❌ Count query failed: {e}")
    
    print("\n🎉 Demo completed!")
    print("\n🔍 Next steps:")
    print("   • Run the full pipeline: uv run python scripts/phase1_gmail_to_neo4j.py")
    print("   • Open Neo4j Browser at: http://localhost:7474")
    print("   • Try query: MATCH (n) RETURN n LIMIT 10")


if __name__ == "__main__":
    main()
