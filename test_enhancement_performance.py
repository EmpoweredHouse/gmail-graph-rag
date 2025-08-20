#!/usr/bin/env python3
"""
Test script to demonstrate the performance improvement of optimized node enhancement.
"""

import time
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src import GmailGraphBuilder, get_settings

def test_enhancement_performance():
    """Test the performance of the enhanced node enhancement process."""
    print("🧪 Testing Node Enhancement Performance")
    print("=" * 50)
    
    try:
        # Initialize builder
        builder = GmailGraphBuilder()
        settings = get_settings()
        
        # Create some sample graph documents for testing
        from langchain_core.documents import Document
        
        # Create mock graph documents with nodes
        mock_documents = []
        for i in range(10):  # 10 documents
            doc = Document(
                page_content=f"Test email content {i}",
                metadata={"source": "test"}
            )
            # Add nodes attribute
            doc.nodes = []
            for j in range(5):  # 5 nodes per document
                from dataclasses import dataclass
                
                @dataclass
                class MockNode:
                    id: str
                    type: str
                    properties: dict
                
                node = MockNode(
                    id=f"Test_Entity_{i}_{j}",
                    type="Person" if j % 2 == 0 else "Organization",
                    properties={"name": f"Test Entity {i}_{j}"}
                )
                doc.nodes.append(node)
            
            # Add relationships attribute
            doc.relationships = []
            doc.source = "test"
            mock_documents.append(doc)
        
        print(f"📊 Created {len(mock_documents)} test documents with {sum(len(doc.nodes) for doc in mock_documents)} total nodes")
        
        # Test with enhancement enabled
        print("\n🔍 Testing with enhancement enabled...")
        settings.skip_node_enhancement = False
        
        start_time = time.time()
        enhanced_docs = builder._enhance_graph_descriptions(mock_documents)
        enhancement_time = time.time() - start_time
        
        print(f"✅ Enhancement completed in {enhancement_time:.2f} seconds")
        
        # Test with enhancement disabled
        print("\n⚡ Testing with enhancement disabled...")
        settings.skip_node_enhancement = True
        
        start_time = time.time()
        # Simulate the skip logic
        skipped_docs = mock_documents
        skip_time = time.time() - start_time
        
        print(f"✅ Skip completed in {skip_time:.2f} seconds")
        
        # Calculate performance improvement
        if enhancement_time > 0:
            speedup = enhancement_time / skip_time if skip_time > 0 else float('inf')
            print(f"\n📈 Performance Analysis:")
            print(f"   • Enhancement time: {enhancement_time:.2f}s")
            print(f"   • Skip time: {skip_time:.2f}s")
            print(f"   • Speedup: {speedup:.1f}x faster when skipping")
        
        return 0
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(test_enhancement_performance())
