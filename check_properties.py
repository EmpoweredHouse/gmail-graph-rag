#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))

# Fix the relative import issue
import config
import neo4j_manager

def check_node_properties():
    neo4j = neo4j_manager.Neo4jManager()
    
    # Check what properties are actually stored
    result = neo4j.query_graph('MATCH (n) RETURN n.id as id, n.type as type, keys(n) as properties LIMIT 10')
    
    print("🔍 Checking actual node properties in database:")
    print("=" * 60)
    
    for row in result:
        print(f"Node: {row['id']} ({row['type']})")
        print(f"Properties: {row['properties']}")
        print("-" * 40)
    
    # Check if content_summary exists anywhere
    print("\n🔍 Checking for content_summary property:")
    result2 = neo4j.query_graph('MATCH (n) WHERE n.content_summary IS NOT NULL RETURN n.id as id, n.content_summary as summary LIMIT 5')
    
    if result2:
        print("✅ Found nodes with content_summary:")
        for row in result2:
            print(f"  {row['id']}: {row['summary'][:100]}...")
    else:
        print("❌ No nodes have content_summary property")
    
    # Check what properties are most common
    print("\n🔍 Most common properties:")
    result3 = neo4j.query_graph('''
        MATCH (n)
        UNWIND keys(n) as prop
        RETURN prop, count(*) as count
        ORDER BY count DESC
        LIMIT 10
    ''')
    
    for row in result3:
        print(f"  {row['prop']}: {row['count']} nodes")

if __name__ == "__main__":
    check_node_properties()
