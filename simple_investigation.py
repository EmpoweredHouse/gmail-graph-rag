#!/usr/bin/env python3
"""
Simple investigation script to see what's actually in the database.
"""

from neo4j import GraphDatabase
import os
from dotenv import load_dotenv

def investigate_database():
    """Directly query the database to see what's stored."""
    
    # Load environment variables from .env file
    load_dotenv()
    
    # Get connection details from environment
    neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    neo4j_username = os.getenv('NEO4J_USERNAME', 'neo4j')
    neo4j_password = os.getenv('NEO4J_PASSWORD')
    
    if not neo4j_password:
        print("❌ NEO4J_PASSWORD not set in environment")
        return
    
    print("🔍 DIRECT DATABASE INVESTIGATION")
    print("=" * 60)
    
    # Connect to Neo4j
    driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_username, neo4j_password))
    
    try:
        with driver.session() as session:
            
            # 1. Check what properties are actually stored
            print("\n📊 1. SAMPLE NODE PROPERTIES:")
            print("-" * 40)
            
            result = session.run("""
                MATCH (n)
                RETURN n.id as id, n.type as type, properties(n) as props
                LIMIT 3
            """)
            
            for record in result:
                print(f"\nNode: {record['id']} ({record['type']})")
                props = record['props']
                for key, value in props.items():
                    if isinstance(value, str) and len(value) > 100:
                        print(f"  {key}: {value[:100]}...")
                    else:
                        print(f"  {key}: {value}")
            
            # 2. Check email nodes specifically
            print("\n📧 2. EMAIL NODES:")
            print("-" * 40)
            
            email_result = session.run("""
                MATCH (e:Email)
                RETURN e.id as id, e.subject as subject, e.sender as sender, e.recipient as recipient, e.date as date
                LIMIT 5
            """)
            
            email_count = 0
            for record in email_result:
                email_count += 1
                print(f"\nEmail {email_count}:")
                print(f"  ID: {record['id']}")
                print(f"  Subject: {record['subject']}")
                print(f"  From: {record['sender']}")
                print(f"  To: {record['recipient']}")
                print(f"  Date: {record['date']}")
            
            if email_count == 0:
                print("❌ No email nodes found!")
            
            # 3. Check if email content is stored
            print("\n📄 3. EMAIL CONTENT CHECK:")
            print("-" * 40)
            
            content_result = session.run("""
                MATCH (n)
                WHERE n.body IS NOT NULL OR n.content IS NOT NULL OR n.text IS NOT NULL
                RETURN n.id as id, n.subject as subject,
                       CASE WHEN n.body IS NOT NULL THEN substring(n.body, 0, 100)
                            WHEN n.content IS NOT NULL THEN substring(n.content, 0, 100)
                            WHEN n.text IS NOT NULL THEN substring(n.text, 0, 100)
                            ELSE 'No content' END as content_preview
                LIMIT 3
            """)
            
            content_count = 0
            for record in content_result:
                content_count += 1
                print(f"\nNode with content {content_count}:")
                print(f"  ID: {record['id']}")
                print(f"  Subject: {record['subject']}")
                print(f"  Content: {record['content_preview']}...")
            
            if content_count == 0:
                print("❌ No nodes with email content found!")
            
            # 4. Check sample relationships
            print("\n🔗 4. SAMPLE RELATIONSHIPS:")
            print("-" * 40)
            
            rel_result = session.run("""
                MATCH (a)-[r]->(b)
                RETURN a.id as source_id, a.name as source_name, a.type as source_type,
                       type(r) as rel_type,
                       b.id as target_id, b.name as target_name, b.type as target_type,
                       properties(r) as rel_props
                LIMIT 5
            """)
            
            for record in rel_result:
                print(f"\n{record['source_name']} ({record['source_type']}) --[{record['rel_type']}]--> {record['target_name']} ({record['target_type']})")
                if record['rel_props']:
                    for key, value in record['rel_props'].items():
                        print(f"  {key}: {value}")
                else:
                    print("  No relationship properties")
            
            # 5. Check for content_summary property
            print("\n📝 5. CONTENT_SUMMARY CHECK:")
            print("-" * 40)
            
            summary_result = session.run("""
                MATCH (n)
                WHERE n.content_summary IS NOT NULL
                RETURN n.id as id, n.content_summary as summary
                LIMIT 3
            """)
            
            summary_count = 0
            for record in summary_result:
                summary_count += 1
                print(f"\nNode with content_summary {summary_count}:")
                print(f"  ID: {record['id']}")
                print(f"  Summary: {record['summary']}")
            
            if summary_count == 0:
                print("❌ No nodes with content_summary property found!")
            
            # 6. Summary
            print("\n📋 6. SUMMARY:")
            print("-" * 40)
            
            total_nodes = session.run("MATCH (n) RETURN count(n) as count").single()['count']
            total_emails = session.run("MATCH (e:Email) RETURN count(e) as count").single()['count']
            total_rels = session.run("MATCH ()-[r]->() RETURN count(r) as count").single()['count']
            
            print(f"📊 Total nodes: {total_nodes}")
            print(f"📊 Email nodes: {total_emails}")
            print(f"📊 Relationships: {total_rels}")
            
            if total_emails > 0:
                print("✅ Email nodes exist - LLMGraphTransformer is creating them")
            else:
                print("❌ No email nodes - LLMGraphTransformer may not be working")
            
            if content_count > 0:
                print("✅ Email content is stored - you can verify relationships")
            else:
                print("❌ No email content stored - cannot verify relationships")
            
            if summary_count > 0:
                print("✅ content_summary properties exist")
            else:
                print("❌ No content_summary properties - LLM not generating them")
    
    except Exception as e:
        print(f"❌ Database query failed: {e}")
    finally:
        driver.close()

if __name__ == "__main__":
    investigate_database()
