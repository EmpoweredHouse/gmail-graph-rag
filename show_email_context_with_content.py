#!/usr/bin/env python3
"""
Show email content and verify relationships now that email content is stored.
"""

from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

def show_email_context_with_content():
    """Show email content and verify relationships."""
    
    # Load environment variables
    load_dotenv()
    
    # Get connection details
    neo4j_uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    neo4j_username = os.getenv('NEO4J_USERNAME', 'neo4j')
    neo4j_password = os.getenv('NEO4J_PASSWORD')
    
    if not neo4j_password:
        print("❌ NEO4J_PASSWORD not set in environment")
        return
    
    print("📧 EMAIL CONTEXT WITH CONTENT VERIFICATION")
    print("=" * 60)
    
    # Connect to Neo4j
    driver = GraphDatabase.driver(neo4j_uri, auth=(neo4j_username, neo4j_password))
    
    try:
        with driver.session() as session:
            
            # 1. Show sample relationships with email context
            print("\n🔗 1. SAMPLE RELATIONSHIPS WITH EMAIL CONTEXT:")
            print("-" * 40)
            
            # Get relationships that have source email tracking
            relationships = session.run("""
                MATCH (a)-[r]->(b)
                WHERE r.source_email_id IS NOT NULL
                RETURN a.id as source_id, a.name as source_name, a.type as source_type,
                       type(r) as relationship_type,
                       b.id as target_id, b.name as target_name, b.type as target_type,
                       r.source_email_id as email_id
                LIMIT 5
            """)
            
            rel_count = 0
            for record in relationships:
                rel_count += 1
                print(f"\n{rel_count}. {record['source_name']} ({record['source_type']}) --[{record['relationship_type']}]--> {record['target_name']} ({record['target_type']})")
                print(f"   📧 Source Email ID: {record['email_id']}")
                
                # Get the email content for this relationship
                email_content = session.run("""
                    MATCH (e:Email {id: $email_id})
                    RETURN e.subject as subject, e.body as body, e.sender as sender, e.recipient as recipient
                """, email_id=record['email_id']).single()
                
                if email_content:
                    print(f"   📄 Email Subject: {email_content['subject']}")
                    print(f"   👤 From: {email_content['sender']} To: {email_content['recipient']}")
                    if email_content['body']:
                        body_preview = email_content['body'][:300] + "..." if len(email_content['body']) > 300 else email_content['body']
                        print(f"   📝 Content: {body_preview}")
                        print(f"   ✅ You can now verify if this relationship makes sense!")
                else:
                    print(f"   ❌ Could not find email content for {record['email_id']}")
            
            if rel_count == 0:
                print("❌ No relationships with source tracking found!")
                print("   You need to rebuild the graph using the new storage method.")
            
            # 2. Show email nodes with full content
            print("\n📧 2. EMAIL NODES WITH FULL CONTENT:")
            print("-" * 40)
            
            email_nodes = session.run("""
                MATCH (e:Email)
                WHERE e.body IS NOT NULL
                RETURN e.id as id, e.subject as subject, e.sender as sender, e.recipient as recipient,
                       substring(e.body, 0, 500) as body_preview
                LIMIT 3
            """)
            
            email_count = 0
            for record in email_nodes:
                email_count += 1
                print(f"\nEmail {email_count}:")
                print(f"  ID: {record['id']}")
                print(f"  Subject: {record['subject']}")
                print(f"  From: {record['sender']} To: {record['recipient']}")
                print(f"  Content: {record['body_preview']}...")
            
            if email_count == 0:
                print("❌ No email nodes with content found!")
                print("   You need to rebuild the graph using the new storage method.")
            
            # 3. Show entities with source tracking
            print("\n👥 3. ENTITIES WITH SOURCE TRACKING:")
            print("-" * 40)
            
            entities = session.run("""
                MATCH (n)
                WHERE n.source_email_id IS NOT NULL AND n.type IN ['Person', 'Organization', 'Concept']
                RETURN n.id as id, n.name as name, n.type as type, n.description as description,
                       n.source_email_id as email_id, n.source_subject as subject
                LIMIT 5
            """)
            
            entity_count = 0
            for record in entities:
                entity_count += 1
                print(f"\nEntity {entity_count}:")
                print(f"  {record['name']} ({record['type']})")
                print(f"  Description: {record['description']}")
                print(f"  Source Email: {record['email_id']}")
                print(f"  Source Subject: {record['subject']}")
            
            if entity_count == 0:
                print("❌ No entities with source tracking found!")
            
            # 4. Example queries you can now run
            print("\n🔍 4. EXAMPLE QUERIES YOU CAN NOW RUN:")
            print("-" * 40)
            
            print("""
            # Find all relationships for a specific person with email context:
            MATCH (p:Person {name: 'John Smith'})-[r]->(target)
            WHERE r.source_email_id IS NOT NULL
            MATCH (e:Email {id: r.source_email_id})
            RETURN p.name, type(r), target.name, e.subject, e.body
            
            # Find all emails that mention a specific organization:
            MATCH (o:Organization {name: 'TechCorp'})
            MATCH (e:Email)
            WHERE e.body CONTAINS o.name
            RETURN e.subject, e.body
            
            # Find all relationships created from a specific email:
            MATCH (a)-[r]->(b)
            WHERE r.source_email_id = 'msg_123'
            MATCH (e:Email {id: r.source_email_id})
            RETURN a.name, type(r), b.name, e.subject
            
            # Verify if a relationship makes sense:
            MATCH (p:Person {name: 'Sarah'})-[r:WORKS_AT]->(o:Organization {name: 'TechCorp'})
            WHERE r.source_email_id IS NOT NULL
            MATCH (e:Email {id: r.source_email_id})
            RETURN e.subject, e.body
            """)
            
            # 5. Summary
            print("\n📋 5. SUMMARY:")
            print("-" * 40)
            
            total_emails_with_body = session.run("MATCH (e:Email) WHERE e.body IS NOT NULL RETURN count(e) as count").single()['count']
            total_rels_with_source = session.run("MATCH ()-[r]->() WHERE r.source_email_id IS NOT NULL RETURN count(r) as count").single()['count']
            
            print(f"📊 Email nodes with body content: {total_emails_with_body}")
            print(f"📊 Relationships with source tracking: {total_rels_with_source}")
            
            if total_emails_with_body > 0:
                print("✅ Email content storage is working!")
                print("✅ You can now verify relationships!")
                print("✅ You can see the actual email content behind each relationship!")
            else:
                print("❌ Email content storage is not working yet.")
                print("   Run: uv run python scripts/gmail_graph_manager.py build")
                print("   This will rebuild the graph with email content storage.")
    
    except Exception as e:
        print(f"❌ Database query failed: {e}")
    finally:
        driver.close()

if __name__ == "__main__":
    show_email_context_with_content()
