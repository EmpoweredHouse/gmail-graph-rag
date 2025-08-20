#!/usr/bin/env python3
"""
Gmail Knowledge Graph Manager

A comprehensive script that provides all the functionality for managing your Gmail Knowledge Graph:
- Build the graph from Gmail emails
- Debug and analyze the graph
- Enhance node descriptions
- Performance testing
- Database management

Usage:
    uv run python scripts/gmail_graph_manager.py [command] [options]

Commands:
    build          Build complete knowledge graph with personalized descriptions
    debug          Analyze and debug the current graph
    enhance        Further enhance existing node descriptions (optional)
    test           Test performance improvements
    clear          Clear the database
    help           Show this help message
"""

import sys
import os
import argparse


# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src import GmailGraphBuilder, Neo4jManager, get_settings


def build_graph(args):
    """Build knowledge graph from Gmail emails."""
    print("🚀 Gmail Knowledge Graph - Building Graph")
    print("=" * 60)
    
    try:
        # Validate environment
        if not validate_environment():
            return 1
        
        # Initialize builder
        builder = GmailGraphBuilder()
        settings = get_settings()
        
        # Check if enhancement should be skipped
        if hasattr(args, 'skip_enhancement') and args.skip_enhancement:
            settings.skip_node_enhancement = True
            print("⚡ Fast mode: Node enhancement disabled")
        
        # Build graph
        print(f"📧 Fetching emails from last {settings.email_fetch_days} days...")
        print(f"📊 Maximum emails to process: {settings.max_emails_per_batch}")
        print(f"⚡ Using {builder._get_max_workers()} parallel workers")
        
        result = builder.build_graph_from_recent_emails(
            days=settings.email_fetch_days,
            max_emails=settings.max_emails_per_batch
        )
        
        if "error" in result:
            print(f"❌ Build failed: {result['error']}")
            return 1
        
        print("\n✅ Graph build completed successfully!")
        print(f"📊 Processed {result['emails_processed']} emails")
        print(f"📋 Created {result['graph_documents']} graph documents")
        
        # Show statistics
        stats = result['statistics']
        print("\n📈 Graph Statistics:")
        for key, value in stats.items():
            print(f"   • {key}: {value}")
        
        return 0
        
    except Exception as e:
        print(f"❌ Build failed: {e}")
        return 1


def debug_graph(args):
    """Analyze and debug the current graph."""
    print("🔍 Gmail Knowledge Graph - Debug Analysis")
    print("=" * 60)
    
    try:
        neo4j = Neo4jManager()
        
        # Test connection
        if not neo4j.test_connection():
            print("❌ Cannot connect to Neo4j database")
            return 1
        
        print("✅ Connected to Neo4j successfully")
        
        # Get basic statistics
        print("\n📊 Basic Graph Statistics:")
        print("-" * 40)
        
        # Count all nodes
        total_nodes_query = "MATCH (n) RETURN count(n) as total_nodes"
        total_nodes_result = neo4j.query_graph(total_nodes_query)
        total_nodes = total_nodes_result[0]['total_nodes'] if total_nodes_result else 0
        print(f"Total nodes: {total_nodes}")
        
        # Count all relationships
        total_rels_query = "MATCH ()-[r]->() RETURN count(r) as total_relationships"
        total_rels_result = neo4j.query_graph(total_rels_query)
        total_relationships = total_rels_result[0]['total_relationships'] if total_rels_result else 0
        print(f"Total relationships: {total_relationships}")
        
        # Analyze node types
        print("\n📋 Node Types Analysis:")
        print("-" * 40)
        
        node_types_query = """
        MATCH (n)
        RETURN labels(n) as node_labels, count(n) as count
        ORDER BY count DESC
        """
        node_types_result = neo4j.query_graph(node_types_query)
        
        for result in node_types_result:
            labels = result['node_labels']
            count = result['count']
            print(f"{labels}: {count} nodes")
        
        # Analyze relationship types
        print("\n🔗 Relationship Types Analysis:")
        print("-" * 40)
        
        rel_types_query = """
        MATCH ()-[r]->()
        RETURN type(r) as relationship_type, count(r) as count
        ORDER BY count DESC
        """
        rel_types_result = neo4j.query_graph(rel_types_query)
        
        if rel_types_result:
            for result in rel_types_result:
                rel_type = result['relationship_type']
                count = result['count']
                print(f"{rel_type}: {count} relationships")
        else:
            print("❌ No relationships found!")
        
        # Check for isolated nodes
        print("\n🔍 Nodes Without Relationships:")
        print("-" * 40)
        
        isolated_nodes_query = """
        MATCH (n)
        WHERE NOT (n)--()
        RETURN labels(n) as node_labels, count(n) as count
        ORDER BY count DESC
        """
        isolated_nodes_result = neo4j.query_graph(isolated_nodes_query)
        
        total_isolated = 0
        for result in isolated_nodes_result:
            labels = result['node_labels']
            count = result['count']
            total_isolated += count
            print(f"{labels}: {count} isolated nodes")
        
        if total_isolated > 0:
            isolation_percentage = (total_isolated / total_nodes) * 100
            print(f"\n⚠️  {total_isolated}/{total_nodes} nodes ({isolation_percentage:.1f}%) are isolated!")
        else:
            print("✅ All nodes have relationships")
        
        # Check node properties completeness
        print("\n📝 Node Properties Analysis:")
        print("-" * 40)
        
        nodes_without_desc_query = """
        MATCH (n)
        WHERE n.description IS NULL OR n.description = '' OR n.description = 'None'
        RETURN labels(n) as node_labels, count(n) as count
        ORDER BY count DESC
        """
        nodes_without_desc_result = neo4j.query_graph(nodes_without_desc_query)
        
        total_without_desc = 0
        for result in nodes_without_desc_result:
            labels = result['node_labels']
            count = result['count']
            total_without_desc += count
            print(f"{labels}: {count} nodes without description")
        
        if total_without_desc > 0:
            missing_desc_percentage = (total_without_desc / total_nodes) * 100
            print(f"\n⚠️  {total_without_desc}/{total_nodes} nodes ({missing_desc_percentage:.1f}%) lack descriptions!")
        else:
            print("✅ All nodes have descriptions")
            missing_desc_percentage = 0.0
        
        # Summary
        print("\n" + "=" * 60)
        print("📋 ANALYSIS SUMMARY")
        print("=" * 60)
        
        print("📊 Graph State:")
        print(f"   • Total nodes: {total_nodes}")
        print(f"   • Total relationships: {total_relationships}")
        print(f"   • Isolated nodes: {total_isolated} ({isolation_percentage:.1f}%)")
        print(f"   • Nodes without descriptions: {total_without_desc} ({missing_desc_percentage:.1f}%)")
        
        return 0
        
    except Exception as e:
        print(f"❌ Debug failed: {e}")
        return 1


def enhance_nodes(args):
    """Further enhance existing node descriptions (optional)."""
    print("✨ Gmail Knowledge Graph - Further Enhance Nodes")
    print("=" * 60)
    print("ℹ️  Note: The 'build' command now includes description generation.")
    
    try:
        neo4j = Neo4jManager()
        settings = get_settings()
        
        # Setup LLM
        if settings.llm_provider == "anthropic":
            from langchain_anthropic import ChatAnthropic
            llm = ChatAnthropic(
                model=settings.llm_model,
                anthropic_api_key=settings.anthropic_api_key,
                temperature=0,
                max_tokens=500
            )
        elif settings.llm_provider == "openai":
            from langchain_openai import ChatOpenAI
            llm = ChatOpenAI(
                model=settings.llm_model,
                openai_api_key=settings.openai_api_key,
                temperature=0
            )
        else:
            print(f"❌ Unsupported LLM provider: {settings.llm_provider}")
            return 1
        
        # Get nodes that need enhancement
        print("🔍 Finding nodes that need enhancement...")
        
        nodes_query = """
        MATCH (n)
        WHERE n.description IS NULL OR n.description = '' OR n.description = 'None'
        RETURN n.id as id, labels(n) as labels, n.type as type, n.name as name
        LIMIT 20
        """
        nodes_result = neo4j.query_graph(nodes_query)
        
        if not nodes_result:
            print("✅ All nodes already have good descriptions!")
            return 0
        
        print(f"📋 Found {len(nodes_result)} nodes to enhance")
        
        # Enhance each node
        enhanced_count = 0
        
        for i, node in enumerate(nodes_result, 1):
            node_id = node['id']
            node_type = node['type']
            node_name = node['name']
            node_labels = node['labels']
            
            print(f"\n📝 Enhancing node {i}/{len(nodes_result)}: {node_id}")
            
            # Create prompt for description generation
            prompt = f"""
            Please provide a personalized, contextual description for this entity that focuses on its impact and relevance to the user's work and situation:
            
            Entity ID: {node_id}
            Entity Type: {node_type}
            Entity Labels: {node_labels}
            Current Name: {node_name if node_name else 'None'}
            
            Generate a description that explains:
            """
            
            if node_type == "Person":
                prompt += """
            - Their role in relation to your work/projects
            - How they interact with you or your organization
            - Their importance to your current work or plans
            - Any pending actions or follow-ups needed
            """
            elif node_type == "Organization":
                prompt += """
            - Their relationship to your business or work
            - Current projects or collaborations
            - Impact on your work plans or decisions
            - Any pending business matters
            """
            elif node_type == "Event":
                prompt += """
            - How it affects your schedule or plans
            - Your role or involvement
            - Required actions or preparations
            - Impact on your work or projects
            """
            elif node_type == "Concept":
                prompt += """
            - How it relates to your current work
            - Impact on your projects or decisions
            - Required actions or considerations
            - Relevance to your business goals
            """
            elif node_type == "Email":
                prompt += """
            - What action is required from you
            - How it affects your current work or plans
            - Urgency or priority level
            - Impact on your projects or decisions
            - Any follow-up needed
            """
            else:
                prompt += """
            - How it affects your work or situation
            - Required actions or decisions
            - Impact on your plans or projects
            - Relevance to your current priorities
            """
            
            prompt += """
            
            Focus on practical impact and required actions rather than generic definitions. Describe how this entity affects your work, plans, or situation specifically.
            """
            
            try:
                # Generate description using LLM
                response = llm.invoke(prompt)
                description = response.content.strip()
                
                print(f"   📄 Generated description: {description[:100]}...")
                
                # Update the node in Neo4j
                escaped_description = description.replace("'", "\\'")
                update_query = f"""
                MATCH (n {{id: '{node_id}'}})
                SET n.description = '{escaped_description}'
                RETURN n
                """
                
                result = neo4j.query_graph(update_query)
                if result:
                    enhanced_count += 1
                    print(f"   ✅ Successfully enhanced node: {node_id}")
                else:
                    print(f"   ❌ Failed to update node: {node_id}")
                
            except Exception as e:
                print(f"   ❌ Failed to enhance node {node_id}: {str(e)[:50]}...")
                continue
        
        print(f"\n✅ Enhancement completed: {enhanced_count}/{len(nodes_result)} nodes enhanced")
        
        # Show final statistics
        desc_query = """
        MATCH (n)
        WHERE n.description IS NOT NULL AND n.description <> '' AND n.description <> 'None'
        RETURN count(n) as with_desc
        """
        with_desc_result = neo4j.query_graph(desc_query)
        with_desc = with_desc_result[0]['with_desc'] if with_desc_result else 0
        
        total_query = "MATCH (n) RETURN count(n) as total"
        total_result = neo4j.query_graph(total_query)
        total = total_result[0]['total'] if total_result else 0
        
        if total > 0:
            desc_percentage = (with_desc / total) * 100
            print(f"📊 Nodes with descriptions: {with_desc}/{total} ({desc_percentage:.1f}%)")
        
        return 0
        
    except Exception as e:
        print(f"❌ Enhancement failed: {e}")
        return 1


def test_performance(args):
    """Test performance improvements."""
    print("🧪 Gmail Knowledge Graph - Performance Test")
    print("=" * 60)
    
    try:
        builder = GmailGraphBuilder()
        settings = get_settings()
        
        print("🔧 Testing with small batch...")
        
        # Fetch small test batch
        test_emails = builder.gmail_client.get_emails(days=7, max_results=5)
        
        if not test_emails:
            print("❌ No test emails found")
            return 1
        
        print(f"✅ Found {len(test_emails)} test emails")
        
        # Process emails
        documents = builder.email_processor.process_emails(test_emails)
        print(f"✅ Created {len(documents)} documents")
        
        # Test extraction
        print("🧠 Testing graph extraction...")
        import time
        start_time = time.time()
        
        graph_documents = builder.graph_transformer.convert_to_graph_documents(documents)
        
        extraction_time = time.time() - start_time
        
        if not graph_documents:
            print("❌ No graph documents created")
            return 1
        
        # Analyze results
        total_nodes = sum(len(doc.nodes) for doc in graph_documents)
        total_rels = sum(len(doc.relationships) for doc in graph_documents)
        
        print("✅ Test completed:")
        print(f"   • Extraction time: {extraction_time:.1f}s")
        print(f"   • Graph documents: {len(graph_documents)}")
        print(f"   • Total nodes: {total_nodes}")
        print(f"   • Total relationships: {total_rels}")
        print(f"   • Parallel workers: {builder._get_max_workers()}")
        
        # Performance recommendations
        print("\n💡 Performance Recommendations:")
        print(f"   • LLM Provider: {settings.llm_provider}")
        print(f"   • Model: {settings.llm_model}")
        print(f"   • Parallel Workers: {settings.parallel_workers}")
        
        if settings.llm_provider == "anthropic":
            print("   • For faster processing, consider using Claude-3-5-Haiku")
        elif settings.llm_provider == "openai":
            print("   • For faster processing, consider using GPT-3.5-turbo")
        
        return 0
        
    except Exception as e:
        print(f"❌ Performance test failed: {e}")
        return 1


def clear_database(args):
    """Clear the database."""
    print("🗑️  Gmail Knowledge Graph - Clear Database")
    print("=" * 60)
    
    confirm = input("Are you sure you want to clear ALL data from the database? (yes/no): ")
    if confirm.lower() != 'yes':
        print("❌ Operation cancelled")
        return 1
    
    try:
        neo4j = Neo4jManager()
        neo4j.clear_database()
        print("✅ Database cleared successfully")
        return 0
        
    except Exception as e:
        print(f"❌ Clear failed: {e}")
        return 1


def validate_environment():
    """Validate that all required environment variables are set."""
    print("🔧 Environment Validation")
    print("-" * 40)
    
    try:
        settings = get_settings()
        
        required_vars = [
            ('GMAIL_CLIENT_ID', settings.gmail_client_id),
            ('GMAIL_CLIENT_SECRET', settings.gmail_client_secret),
            ('NEO4J_PASSWORD', settings.neo4j_password),
        ]
        
        # Add LLM API key based on provider
        if settings.llm_provider == "openai":
            required_vars.append(('OPENAI_API_KEY', settings.openai_api_key))
        elif settings.llm_provider == "anthropic":
            required_vars.append(('ANTHROPIC_API_KEY', settings.anthropic_api_key))
        
        missing = []
        for var_name, var_value in required_vars:
            if not var_value or var_value == "test":
                missing.append(var_name)
            else:
                print(f"✅ {var_name}: {'*' * min(8, len(str(var_value)))}...")
        
        if missing:
            print(f"\n❌ Missing required environment variables: {', '.join(missing)}")
            print("   Please copy .env.example to .env and fill in your credentials")
            return False
        
        print(f"🔧 Neo4j URI: {settings.neo4j_uri}")
        print(f"🔧 LLM Provider: {settings.llm_provider}")
        print(f"🔧 LLM Model: {settings.llm_model}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Gmail Knowledge Graph Manager",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  uv run python scripts/gmail_graph_manager.py build
  uv run python scripts/gmail_graph_manager.py build --skip-enhancement  # Faster processing
  uv run python scripts/gmail_graph_manager.py debug
  uv run python scripts/gmail_graph_manager.py enhance
  uv run python scripts/gmail_graph_manager.py test
  uv run python scripts/gmail_graph_manager.py clear
        """
    )
    
    parser.add_argument('command', choices=['build', 'debug', 'enhance', 'test', 'clear', 'help'],
                       help='Command to execute')
    
    # Add build-specific options
    build_group = parser.add_argument_group('Build options')
    build_group.add_argument('--skip-enhancement', action='store_true',
                            help='Skip node enhancement for faster processing')
    
    args = parser.parse_args()
    
    if args.command == 'help':
        parser.print_help()
        return 0
    elif args.command == 'build':
        return build_graph(args)
    elif args.command == 'debug':
        return debug_graph(args)
    elif args.command == 'enhance':
        return enhance_nodes(args)
    elif args.command == 'test':
        return test_performance(args)
    elif args.command == 'clear':
        return clear_database(args)


if __name__ == "__main__":
    sys.exit(main())
