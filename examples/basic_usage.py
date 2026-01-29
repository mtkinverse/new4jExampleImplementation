"""
Basic usage examples for Neo4j document processing.
"""
import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from parsers import ParserFactory, PDFParser, ExcelParser
from neo4j_client import Neo4jConnection, GraphBuilder, QueryExecutor


def example_1_parse_documents():
    """Example 1: Parse different document types."""
    print("\n" + "=" * 60)
    print("Example 1: Document Parsing")
    print("=" * 60)
    
    # Create demo files
    demo_dir = Path("demo_documents")
    demo_dir.mkdir(exist_ok=True)
    
    pdf_file = demo_dir / "test.pdf"
    pdf_file.write_text("dummy")
    
    # Parse using factory
    parser = ParserFactory.get_parser(str(pdf_file))
    parsed_data = parser.parse()
    
    print(f"\nParsed: {parsed_data['metadata']['file_name']}")
    print(f"Type: {parsed_data['metadata']['file_type']}")
    print(f"Entities found: {len(parsed_data['content']['extracted_entities'])}")
    
    for entity in parsed_data['content']['extracted_entities']:
        print(f"  - {entity['type']}: {entity['value']}")


def example_2_build_graph():
    """Example 2: Build graph from parsed documents."""
    print("\n" + "=" * 60)
    print("Example 2: Building Graph")
    print("=" * 60)
    
    # Connect to Neo4j
    connection = Neo4jConnection()
    
    if not connection.verify_connectivity():
        print("❌ Neo4j not available. Start with: docker-compose up -d")
        return
    
    # Initialize graph builder
    graph_builder = GraphBuilder(connection)
    
    # Parse a document
    demo_dir = Path("demo_documents")
    demo_dir.mkdir(exist_ok=True)
    pdf_file = demo_dir / "example.pdf"
    pdf_file.write_text("dummy")
    
    parser = PDFParser(str(pdf_file))
    parsed_data = parser.parse()
    
    # Build graph
    doc_id = graph_builder.build_graph_from_document(parsed_data)
    print(f"\n✓ Created document node: {doc_id}")
    print(f"✓ Created {len(parsed_data['content']['extracted_entities'])} entity nodes")
    
    connection.close()


def example_3_query_graph():
    """Example 3: Query the graph."""
    print("\n" + "=" * 60)
    print("Example 3: Querying Graph")
    print("=" * 60)
    
    # Connect to Neo4j
    connection = Neo4jConnection()
    
    if not connection.verify_connectivity():
        print("❌ Neo4j not available")
        return
    
    # Initialize query executor
    query_executor = QueryExecutor(connection)
    
    # Get statistics
    stats = query_executor.get_graph_statistics()
    print(f"\nGraph Statistics:")
    print(f"  Total Nodes: {stats['total_nodes']}")
    print(f"  Total Relationships: {stats['total_relationships']}")
    
    # Find all documents
    documents = query_executor.find_nodes_by_label('Document', limit=10)
    print(f"\nDocuments in graph: {len(documents)}")
    
    # Find all PERSON entities
    persons = query_executor.find_nodes_by_label('PERSON', limit=10)
    print(f"PERSON entities: {len(persons)}")
    
    if persons:
        for person in persons[:3]:
            print(f"  - {person['n']['value']}")
    
    # Custom query
    custom_query = """
    MATCH (d:Document)-[r:CONTAINS]->(e:Entity)
    RETURN d.file_name as document, count(e) as entity_count
    """
    results = query_executor.execute(custom_query)
    
    print(f"\nEntities per document:")
    for result in results:
        print(f"  {result['document']}: {result['entity_count']} entities")
    
    connection.close()


def example_4_advanced_queries():
    """Example 4: Advanced query patterns."""
    print("\n" + "=" * 60)
    print("Example 4: Advanced Queries")
    print("=" * 60)
    
    connection = Neo4jConnection()
    
    if not connection.verify_connectivity():
        print("❌ Neo4j not available")
        return
    
    query_executor = QueryExecutor(connection)
    
    # Find documents containing specific entity
    print("\n1. Find documents containing 'John Doe':")
    docs = query_executor.find_documents_containing_entity('John Doe')
    print(f"   Found {len(docs)} documents")
    
    # Find all relationships
    print("\n2. Find all CONTAINS relationships:")
    rels = query_executor.find_relationships('CONTAINS', limit=5)
    print(f"   Found {len(rels)} relationships")
    
    # Complex pattern matching
    print("\n3. Find co-occurring entities:")
    query = """
    MATCH (d:Document)-[:CONTAINS]->(e1:Entity),
          (d)-[:CONTAINS]->(e2:Entity)
    WHERE e1 <> e2
    RETURN e1.value as entity1, e2.value as entity2, d.file_name as document
    LIMIT 5
    """
    results = query_executor.execute(query)
    
    for result in results:
        print(f"   {result['entity1']} & {result['entity2']} in {result['document']}")
    
    connection.close()


if __name__ == "__main__":
    print("\n🚀 Neo4j Document Processing - Basic Examples\n")
    
    # Run examples
    example_1_parse_documents()
    example_2_build_graph()
    example_3_query_graph()
    example_4_advanced_queries()
    
    print("\n" + "=" * 60)
    print("✓ All examples completed!")
    print("=" * 60)
