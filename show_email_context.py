#!/usr/bin/env python3
"""
Show email context behind nodes and relationships to verify LLMGraphTransformer accuracy.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))

from neo4j_manager import Neo4jManager
from gmail_client import GmailClient
from email_processor import EmailProcessor

def show_email_context():
    """Show the actual email content behind nodes and relationships."""
    neo4j = Neo4jManager()
    gmail_client = GmailClient()
    email_processor = EmailProcessor()
    
    print("📧 EMAIL CONTEXT INVESTIGATION")
    print("=" * 60)
    
    # 1. Get sample relationships
    print("\n🔗 1. SAMPLE RELATIONSHIPS FROM DATABASE:")
    print("-" * 40)
    
    relationships = neo4j.query_graph("""
        MATCH (a)-[r]->(b)
        RETURN a.id as source_id, a.name as source_name, a.type as source_type,
               type(r) as relationship_type,
               b.id as target_id, b.name as target_name, b.type as target_type
        LIMIT 10
    """)
    
    if not relationships:
        print("❌ No relationships found in database!")
        return
    
    print(f"Found {len(relationships)} relationships to analyze:")
    
    for i, rel in enumerate(relationships, 1):
        print(f"\n{i}. {rel['source_name']} ({rel['source_type']}) --[{rel['relationship_type']}]--> {rel['target_name']} ({rel['target_type']})")
        
        # 2. Try to find email context for this relationship
        print(f"   🔍 Looking for email context...")
        
        # Check if we have email metadata
        email_context = neo4j.query_graph(f"""
            MATCH (e:Email)
            WHERE e.sender = '{rel['source_id']}' OR e.recipient = '{rel['source_id']}' 
               OR e.sender = '{rel['target_id']}' OR e.recipient = '{rel['target_id']}'
            RETURN e.subject as subject, e.sender as sender, e.recipient as recipient, e.date as date
            LIMIT 3
        """)
        
        if email_context:
            print(f"   📧 Found {len(email_context)} related emails:")
            for email in email_context:
                print(f"      Subject: {email['subject']}")
                print(f"      From: {email['sender']} To: {email['recipient']}")
                print(f"      Date: {email['date']}")
        else:
            print(f"   ❌ No email context found for this relationship")
    
    # 3. Check what email data we actually have stored
    print("\n📊 2. EMAIL DATA IN DATABASE:")
    print("-" * 40)
    
    email_nodes = neo4j.query_graph("""
        MATCH (e:Email)
        RETURN e.id as id, e.subject as subject, e.sender as sender, e.recipient as recipient, e.date as date
        LIMIT 5
    """)
    
    if email_nodes:
        print(f"✅ Found {len(email_nodes)} email nodes in database:")
        for email in email_nodes:
            print(f"\n   Email ID: {email['id']}")
            print(f"   Subject: {email['subject']}")
            print(f"   From: {email['sender']}")
            print(f"   To: {email['recipient']}")
            print(f"   Date: {email['date']}")
    else:
        print("❌ No email nodes found in database!")
    
    # 4. Check if we have any stored email content
    print("\n📄 3. STORED EMAIL CONTENT:")
    print("-" * 40)
    
    # Look for any property that might contain email body/content
    content_nodes = neo4j.query_graph("""
        MATCH (n)
        WHERE n.body IS NOT NULL OR n.content IS NOT NULL OR n.text IS NOT NULL
        RETURN n.id as id, n.subject as subject, 
               CASE WHEN n.body IS NOT NULL THEN substring(n.body, 0, 200) 
                    WHEN n.content IS NOT NULL THEN substring(n.content, 0, 200)
                    WHEN n.text IS NOT NULL THEN substring(n.text, 0, 200)
                    ELSE 'No content' END as content_preview
        LIMIT 5
    """)
    
    if content_nodes:
        print(f"✅ Found {len(content_nodes)} nodes with email content:")
        for node in content_nodes:
            print(f"\n   {node['id']}: {node['subject']}")
            print(f"   Content: {node['content_preview']}...")
    else:
        print("❌ No nodes with email content found!")
    
    # 5. Check what the LLM actually extracted vs what was in emails
    print("\n🤖 4. LLM EXTRACTION ANALYSIS:")
    print("-" * 40)
    
    # Get some sample entities
    entities = neo4j.query_graph("""
        MATCH (n)
        WHERE n.type IN ['Person', 'Organization', 'Concept']
        RETURN n.id as id, n.name as name, n.type as type, n.description as description
        LIMIT 5
    """)
    
    if entities:
        print(f"✅ Found {len(entities)} entities extracted by LLM:")
        for entity in entities:
            print(f"\n   {entity['name']} ({entity['type']})")
            print(f"   ID: {entity['id']}")
            if entity['description']:
                print(f"   Description: {entity['description']}")
            else:
                print(f"   Description: None")
    else:
        print("❌ No entities found!")
    
    # 6. Recommendations
    print("\n💡 5. RECOMMENDATIONS:")
    print("-" * 40)
    
    # Check if we have the basic data needed
    total_emails = neo4j.query_graph("MATCH (e:Email) RETURN count(e) as count")[0]['count']
    total_entities = neo4j.query_graph("MATCH (n) WHERE n.type IN ['Person', 'Organization', 'Concept'] RETURN count(n) as count")[0]['count']
    total_relationships = neo4j.query_graph("MATCH ()-[r]->() RETURN count(r) as count")[0]['count']
    
    print(f"📊 Database contains:")
    print(f"   • {total_emails} email nodes")
    print(f"   • {total_entities} entity nodes")
    print(f"   • {total_relationships} relationships")
    
    if total_emails == 0:
        print("\n❌ PROBLEM: No email nodes found!")
        print("   This suggests the LLMGraphTransformer may not be creating Email nodes properly.")
        print("   The system should create Email nodes for each processed email.")
    
    if total_entities == 0:
        print("\n❌ PROBLEM: No entity nodes found!")
        print("   This suggests the LLMGraphTransformer may not be extracting entities properly.")
    
    if total_relationships == 0:
        print("\n❌ PROBLEM: No relationships found!")
        print("   This suggests the LLMGraphTransformer may not be creating relationships properly.")
    
    # Check if we have email content stored
    nodes_with_content = neo4j.query_graph("""
        MATCH (n)
        WHERE n.body IS NOT NULL OR n.content IS NOT NULL OR n.text IS NOT NULL
        RETURN count(n) as count
    """)[0]['count']
    
    if nodes_with_content == 0:
        print("\n❌ PROBLEM: No email content stored!")
        print("   This means you cannot verify if relationships are correct.")
        print("   The system should store email content for verification.")
    
    print("\n🔧 SUGGESTED FIXES:")
    print("   1. Modify the graph builder to store email content in nodes")
    print("   2. Add email_id references to link entities back to source emails")
    print("   3. Store email body/content for relationship verification")
    print("   4. Add debugging to see what LLMGraphTransformer actually extracts")

if __name__ == "__main__":
    show_email_context()
