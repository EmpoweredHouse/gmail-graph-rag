#!/usr/bin/env python3
"""
Direct Neo4j connection test to diagnose storage issues.
"""

from neo4j import GraphDatabase
from src.config import get_settings

def test_direct_neo4j():
    """Test direct Neo4j operations without langchain."""
    settings = get_settings()
    
    print("🔍 Testing direct Neo4j connection...")
    
    # Direct Neo4j driver connection
    driver = GraphDatabase.driver(
        settings.neo4j_uri,
        auth=(settings.neo4j_username, settings.neo4j_password),
        database=settings.neo4j_database
    )
    
    try:
        with driver.session(database=settings.neo4j_database) as session:
            # Test basic connectivity
            result = session.run("RETURN 1 as test")
            record = result.single()
            print(f"✅ Basic connection: {record['test']}")
            
            # Test node creation
            print("🔍 Creating test node...")
            create_result = session.run("""
                CREATE (p:TestPerson {name: 'John Doe', email: 'john@example.com'}) 
                RETURN p
            """)
            node = create_result.single()
            print(f"✅ Created node: {node['p']}")
            
            # Test node count
            count_result = session.run("MATCH (n) RETURN count(n) as count")
            count = count_result.single()['count']
            print(f"📊 Total nodes in database: {count}")
            
            # Clean up
            session.run("MATCH (p:TestPerson {name: 'John Doe'}) DELETE p")
            print("🧹 Cleaned up test node")
            
            return True
            
    except Exception as e:
        print(f"❌ Direct Neo4j test failed: {e}")
        return False
    finally:
        driver.close()

def test_langchain_neo4j():
    """Test langchain Neo4j integration."""
    from langchain_neo4j import Neo4jGraph
    settings = get_settings()
    
    print("\n🔍 Testing langchain Neo4j integration...")
    
    try:
        graph = Neo4jGraph(
            url=settings.neo4j_uri,
            username=settings.neo4j_username,
            password=settings.neo4j_password,
            database=settings.neo4j_database
        )
        
        # Test basic query
        result = graph.query("RETURN 1 as test")
        print(f"✅ Langchain basic query: {result}")
        
        # Test node creation via langchain
        print("🔍 Creating test node via langchain...")
        create_result = graph.query("""
            CREATE (p:TestPerson2 {name: 'Jane Doe', email: 'jane@example.com'}) 
            RETURN p
        """)
        print(f"✅ Created via langchain: {create_result}")
        
        # Test count
        count_result = graph.query("MATCH (n) RETURN count(n) as count")
        print(f"📊 Nodes via langchain: {count_result}")
        
        # Clean up
        graph.query("MATCH (p:TestPerson2 {name: 'Jane Doe'}) DELETE p")
        print("🧹 Cleaned up langchain test node")
        
        return True
        
    except Exception as e:
        print(f"❌ Langchain Neo4j test failed: {e}")
        return False

if __name__ == "__main__":
    success1 = test_direct_neo4j()
    success2 = test_langchain_neo4j()
    
    if success1 and success2:
        print("\n✅ All Neo4j tests passed - issue must be in graph document storage")
    else:
        print(f"\n❌ Neo4j tests failed - direct: {success1}, langchain: {success2}")