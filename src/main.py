"""
Main application demonstrating the complete Neo4j workflow.
"""
import os
import sys
from pathlib import Path

# Add src directory to Python path (in case running from project root)
sys.path.insert(0, str(Path(__file__).parent))

from parsers import ParserFactory
from neo4j_client import Neo4jConnection, GraphBuilder, QueryExecutor, GraphRetriever


def main():
    """Main function demonstrating the complete workflow."""
    
    print("=" * 60)
    print("Neo4j Complete Flow Demonstration")
    print("=" * 60)
    
    # Step 1: Initialize Neo4j connection
    print("\n[Step 1] Connecting to Neo4j...")
    connection = Neo4jConnection()
    
    if not connection.verify_connectivity():
        print("❌ Failed to connect to Neo4j. Please ensure Docker container is running.")
        print("   Run: docker-compose up -d")
        return
    
    print("✓ Successfully connected to Neo4j")
    
    # Step 2: Initialize components
    print("\n[Step 2] Initializing components...")
    graph_builder = GraphBuilder(connection)
    query_executor = QueryExecutor(connection)
    graph_retriever = GraphRetriever(connection)
    print("✓ Components initialized")
    
    # Step 3: Clear existing data (optional)
    print("\n[Step 3] Clearing existing data...")
    graph_builder.clear_database()
    print("✓ Database cleared")
    
    # Step 4: Parse documents and build graph
    print("\n[Step 4] Parsing documents and building graph...")
    
    # Create dummy document files for demonstration
    demo_files = create_demo_files()
    
    document_ids = []
    for file_path in demo_files:
        try:
            # Get appropriate parser
            parser = ParserFactory.get_parser(file_path)
            print(f"\n  Parsing: {Path(file_path).name}")
            
            # Parse document
            parsed_data = parser.parse()
            print(f"    - Extracted {len(parsed_data['content'].get('extracted_entities', []))} entities")
            
            # Build graph from parsed data
            doc_id = graph_builder.build_graph_from_document(parsed_data)
            document_ids.append(doc_id)
            print(f"    - Created document node: {doc_id}")
            
        except Exception as e:
            print(f"    ❌ Error processing {file_path}: {e}")
    
    print(f"\n✓ Created {len(document_ids)} document nodes")
    
    # Step 5: Execute queries
    print("\n[Step 5] Executing queries...")
    
    # Get graph statistics
    stats = query_executor.get_graph_statistics()
    print(f"\n  Graph Statistics:")
    print(f"    - Total Nodes: {stats['total_nodes']}")
    print(f"    - Total Relationships: {stats['total_relationships']}")
    print(f"    - Nodes by Label: {stats['nodes_by_label']}")
    print(f"    - Relationships by Type: {stats['relationships_by_type']}")
    
    # Find all PERSON entities
    persons = query_executor.find_nodes_by_label('PERSON', limit=10)
    print(f"\n  Found {len(persons)} PERSON entities:")
    for person in persons[:5]:  # Show first 5
        print(f"    - {person['n']['value']}")
    
    # Find documents containing a specific entity
    if persons:
        entity_value = persons[0]['n']['value']
        docs = query_executor.find_documents_containing_entity(entity_value)
        print(f"\n  Documents containing '{entity_value}': {len(docs)}")
    
    # Step 6: Retrieve and export graph
    print("\n[Step 6] Retrieving and exporting graph...")
    
    # Get visualization-friendly format
    vis_data = graph_retriever.get_graph_for_visualization(limit=100)
    print(f"    - Nodes for visualization: {len(vis_data['nodes'])}")
    print(f"    - Edges for visualization: {len(vis_data['edges'])}")
    
    # Export to JSON
    output_file = "graph_export.json"
    graph_retriever.export_to_json(output_file, limit=100)
    print(f"    - Exported graph to: {output_file}")
    
    # Step 7: Visualization instructions
    print("\n[Step 7] Visualization with Neo4j Bloom")
    print("=" * 60)
    print("\n📊 To visualize your graph:")
    print("   1. Open Neo4j Browser: http://localhost:7474")
    print("   2. Login with:")
    print("      - Username: neo4j")
    print("      - Password: password123")
    print("   3. Click on 'Bloom' in the left sidebar")
    print("   4. Use Bloom's search to explore:")
    print("      - Search for 'Document' to see all documents")
    print("      - Search for 'PERSON' to see all people")
    print("      - Click on nodes to expand relationships")
    print("   5. Try these Cypher queries in Neo4j Browser:")
    print("      - MATCH (n) RETURN n LIMIT 25")
    print("      - MATCH (d:Document)-[r:CONTAINS]->(e:Entity) RETURN d, r, e")
    print("      - MATCH (p:PERSON) RETURN p")
    
    print("\n" + "=" * 60)
    print("✓ Workflow completed successfully!")
    print("=" * 60)
    
    # Close connection
    connection.close()


def create_demo_files():
    """Create dummy files for demonstration."""
    demo_dir = Path("demo_documents")
    demo_dir.mkdir(exist_ok=True)
    
    files = []
    
    # Create dummy PDF
    pdf_file = demo_dir / "sample.pdf"
    pdf_file.write_text("Dummy PDF content")
    files.append(str(pdf_file))
    
    # Create dummy Excel
    excel_file = demo_dir / "sample.xlsx"
    excel_file.write_text("Dummy Excel content")
    files.append(str(excel_file))
    
    # Create dummy DOCX
    docx_file = demo_dir / "sample.docx"
    docx_file.write_text("Dummy DOCX content")
    files.append(str(docx_file))
    
    # Create dummy text file
    text_file = demo_dir / "sample.txt"
    text_file.write_text("Dummy text content")
    files.append(str(text_file))
    
    return files


if __name__ == "__main__":
    main()
