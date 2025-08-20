#!/usr/bin/env python3
"""
Investigate the knowledge graph to understand email content behind nodes and relationships.
This will help verify if LLMGraphTransformer is working correctly.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))

# Fix imports
import config
import neo4j_manager

def investigate_graph():
    """Investigate the knowledge graph to understand the data."""
    neo4j = neo4j_manager.Neo4jManager()
    
    print("🔍 INVESTIGATING KNOWLEDGE GRAPH")
    print("=" * 60)
    
    # 1. Check what properties are actually stored
    print("\n📊 1. NODE PROPERTIES ANALYSIS:")
    print("-" * 40)
    
    # Get sample nodes with all their properties
    result = neo4j.query_graph("""
        MATCH (n)
        RETURN n.id as id, n.type as type, properties(n) as props
        LIMIT 5
    """)
    
    for row in result:
        print(f"\nNode: {row['id']} ({row['type']})")
        props = row['props']
        for key, value in props.items():
            if isinstance(value, str) and len(value) > 100:
                print(f"  {key}: {value[:100]}...")
            else:
                print(f"  {key}: {value}")
    
    # 2. Check if we have any email content stored
    print("\n📧 2. EMAIL CONTENT ANALYSIS:")
    print("-" * 40)
    
    # Look for email-related properties
    email_props = neo4j.query_graph("""
        MATCH (n)
        WHERE n.subject IS NOT NULL OR n.sender IS NOT NULL OR n.recipient IS NOT NULL
        RETURN n.id as id, n.subject as subject, n.sender as sender, n.recipient as recipient
        LIMIT 10
    """)
    
    if email_props:
        print("✅ Found nodes with email properties:")
        for row in email_props:
            print(f"  {row['id']}: {row['subject']} (from: {row['sender']} to: {row['recipient']})")
    else:
        print("❌ No nodes with email properties found!")
    
    # 3. Check relationships and their context
    print("\n🔗 3. RELATIONSHIP ANALYSIS:")
    print("-" * 40)
    
    # Get sample relationships with their properties
    rels = neo4j.query_graph("""
        MATCH (a)-[r]->(b)
        RETURN a.id as source, type(r) as rel_type, b.id as target, properties(r) as rel_props
        LIMIT 10
    """)
    
    for row in rels:
        print(f"\n{row['source']} --[{row['rel_type']}]--> {row['target']}")
        if row['rel_props']:
            for key, value in row['rel_props'].items():
                print(f"  {key}: {value}")
        else:
            print("  No relationship properties")
    
    # 4. Check if we have any content_summary or description
    print("\n📝 4. CONTENT SUMMARY ANALYSIS:")
    print("-" * 40)
    
    summaries = neo4j.query_graph("""
        MATCH (n)
        WHERE n.content_summary IS NOT NULL OR n.description IS NOT NULL
        RETURN n.id as id, n.content_summary as summary, n.description as desc
        LIMIT 5
    """)
    
    if summaries:
        print("✅ Found nodes with content summaries/descriptions:")
        for row in summaries:
            print(f"\n{row['id']}:")
            if row['summary']:
                print(f"  content_summary: {row['summary']}")
            if row['desc']:
                print(f"  description: {row['desc']}")
    else:
        print("❌ No nodes with content summaries or descriptions!")
    
    # 5. Check for email metadata
    print("\n📋 5. EMAIL METADATA ANALYSIS:")
    print("-" * 40)
    
    metadata = neo4j.query_graph("""
        MATCH (n)
        WHERE n.email_id IS NOT NULL OR n.thread_id IS NOT NULL OR n.message_id IS NOT NULL
        RETURN n.id as id, n.email_id as email_id, n.thread_id as thread_id, n.message_id as message_id
        LIMIT 5
    """)
    
    if metadata:
        print("✅ Found nodes with email metadata:")
        for row in metadata:
            print(f"  {row['id']}: email_id={row['email_id']}, thread_id={row['thread_id']}, message_id={row['message_id']}")
    else:
        print("❌ No nodes with email metadata found!")
    
    # 6. Check what the LLM actually extracted
    print("\n🤖 6. LLM EXTRACTION ANALYSIS:")
    print("-" * 40)
    
    # Look for nodes that might have been created by LLM
    llm_nodes = neo4j.query_graph("""
        MATCH (n)
        WHERE n.name IS NOT NULL AND n.type IS NOT NULL
        RETURN n.id as id, n.name as name, n.type as type, n.description as desc
        LIMIT 10
    """)
    
    if llm_nodes:
        print("✅ Found nodes that appear to be LLM-extracted:")
        for row in llm_nodes:
            print(f"  {row['id']} ({row['type']}): {row['name']}")
            if row['desc']:
                print(f"    Description: {row['desc']}")
    else:
        print("❌ No LLM-extracted nodes found!")
    
    # 7. Check for any stored email content
    print("\n📄 7. STORED EMAIL CONTENT:")
    print("-" * 40)
    
    # Look for any property that might contain email content
    content_props = neo4j.query_graph("""
        MATCH (n)
        WHERE any(prop in keys(n) WHERE prop CONTAINS 'content' OR prop CONTAINS 'body' OR prop CONTAINS 'text')
        RETURN n.id as id, keys(n) as properties
        LIMIT 5
    """)
    
    if content_props:
        print("✅ Found nodes with content-related properties:")
        for row in content_props:
            print(f"  {row['id']}: {row['properties']}")
    else:
        print("❌ No nodes with content-related properties found!")
    
    # 8. Summary and recommendations
    print("\n📋 8. ANALYSIS SUMMARY:")
    print("-" * 40)
    
    total_nodes = neo4j.query_graph("MATCH (n) RETURN count(n) as count")[0]['count']
    total_rels = neo4j.query_graph("MATCH ()-[r]->() RETURN count(r) as count")[0]['count']
    
    print(f"📊 Total nodes: {total_nodes}")
    print(f"📊 Total relationships: {total_rels}")
    
    # Check if we have meaningful data
    nodes_with_desc = neo4j.query_graph("MATCH (n) WHERE n.description IS NOT NULL RETURN count(n) as count")[0]['count']
    nodes_with_email = neo4j.query_graph("MATCH (n) WHERE n.subject IS NOT NULL OR n.sender IS NOT NULL RETURN count(n) as count")[0]['count']
    
    print(f"📊 Nodes with descriptions: {nodes_with_desc}")
    print(f"📊 Nodes with email data: {nodes_with_email}")
    
    if nodes_with_desc > 0:
        print("✅ LLM enhancement appears to be working")
    else:
        print("❌ LLM enhancement may not be working")
    
    if nodes_with_email > 0:
        print("✅ Email data appears to be stored")
    else:
        print("❌ Email data may not be stored properly")

if __name__ == "__main__":
    investigate_graph()
