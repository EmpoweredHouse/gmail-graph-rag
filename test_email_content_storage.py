#!/usr/bin/env python3
"""
Test script to verify that email content is now being stored in the database.
"""

from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

def test_email_content_storage():
    """Test if email content is now being stored."""
    
    # Load environment variables
    load_dotenv()
    
    # Get connection details
    neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    neo4j_username = os.getenv('NEO4J_USERNAME', 'neo4j')
    neo4j_password = os.getenv('NEO4J_PASSWORD')
    
    if not neo4j_password:
        print("❌ NEO4J_PASSWORD not set in environment")
        return
    
    print("🔍 TESTING EMAIL CONTENT STORAGE")
    print("=" * 60)
    
    # Connect to Neo4j
    driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_username, neo4j_password))
    
    try:
        with driver.session() as session:
            
            # 1. Check if email nodes have body content
            print("\n📧 1. CHECKING EMAIL CONTENT:")
            print("-" * 40)
            
            email_content_result = session.run("""
                MATCH (e:Email)
                WHERE e.body IS NOT NULL
                RETURN e.id as id, e.subject as subject, substring(e.body, 0, 200) as body_preview
                LIMIT 5
            """)
            
            content_count = 0
            for record in email_content_result:
                content_count += 1
                print(f"\nEmail with content {content_count}:")
                print(f"  ID: {record['id']}")
                print(f"  Subject: {record['subject']}")
                print(f"  Body preview: {record['body_preview']}...")
            
            if content_count == 0:
                print("❌ No email nodes with body content found!")
                print("   This means the new storage method hasn't been used yet.")
            else:
                print(f"✅ Found {content_count} email nodes with body content!")
            
            # 2. Check for source tracking
            print("\n🔗 2. CHECKING SOURCE TRACKING:")
            print("-" * 40)
            
            source_tracking_result = session.run("""
                MATCH (n)
                WHERE n.source_email_id IS NOT NULL OR n.source_subject IS NOT NULL
                RETURN n.id as id, n.type as type, n.source_email_id as email_id, n.source_subject as subject
                LIMIT 5
            """)
            
            tracking_count = 0
            for record in source_tracking_result:
                tracking_count += 1
                print(f"\nNode with source tracking {tracking_count}:")
                print(f"  ID: {record['id']} ({record['type']})")
                print(f"  Source email ID: {record['email_id']}")
                print(f"  Source subject: {record['subject']}")
            
            if tracking_count == 0:
                print("❌ No nodes with source tracking found!")
            else:
                print(f"✅ Found {tracking_count} nodes with source tracking!")
            
            # 3. Check relationships with source tracking
            print("\n🔗 3. CHECKING RELATIONSHIP SOURCE TRACKING:")
            print("-" * 40)
            
            rel_source_result = session.run("""
                MATCH (a)-[r]->(b)
                WHERE r.source_email_id IS NOT NULL
                RETURN a.id as source_id, type(r) as rel_type, b.id as target_id, r.source_email_id as email_id
                LIMIT 5
            """)
            
            rel_tracking_count = 0
            for record in rel_source_result:
                rel_tracking_count += 1
                print(f"\nRelationship with source tracking {rel_tracking_count}:")
                print(f"  {record['source_id']} --[{record['rel_type']}]--> {record['target_id']}")
                print(f"  Source email ID: {record['email_id']}")
            
            if rel_tracking_count == 0:
                print("❌ No relationships with source tracking found!")
            else:
                print(f"✅ Found {rel_tracking_count} relationships with source tracking!")
            
            # 4. Summary
            print("\n📋 4. SUMMARY:")
            print("-" * 40)
            
            total_emails = session.run("MATCH (e:Email) RETURN count(e) as count").single()['count']
            emails_with_body = session.run("MATCH (e:Email) WHERE e.body IS NOT NULL RETURN count(e) as count").single()['count']
            nodes_with_source = session.run("MATCH (n) WHERE n.source_email_id IS NOT NULL RETURN count(n) as count").single()['count']
            rels_with_source = session.run("MATCH ()-[r]->() WHERE r.source_email_id IS NOT NULL RETURN count(r) as count").single()['count']
            
            print(f"📊 Total email nodes: {total_emails}")
            print(f"📊 Email nodes with body content: {emails_with_body}")
            print(f"📊 Nodes with source tracking: {nodes_with_source}")
            print(f"📊 Relationships with source tracking: {rels_with_source}")
            
            if emails_with_body > 0:
                print("✅ Email content storage is working!")
            else:
                print("❌ Email content storage is not working yet.")
                print("   You need to rebuild the graph using the new storage method.")
            
            if nodes_with_source > 0 or rels_with_source > 0:
                print("✅ Source tracking is working!")
            else:
                print("❌ Source tracking is not working yet.")
    
    except Exception as e:
        print(f"❌ Database query failed: {e}")
    finally:
        driver.close()

if __name__ == "__main__":
    test_email_content_storage()
