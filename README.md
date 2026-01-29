# Neo4j Complete Flow Implementation

A complete Python implementation for parsing documents, building knowledge graphs in Neo4j, and visualizing with Neo4j Bloom.

## Features

- 📄 **Document Parsing**: Support for PDF, Excel, Word, and text files
- 🔗 **Graph Building**: Automatic graph construction from parsed documents
- 🔍 **Query Execution**: Rich query API with common patterns
- 📊 **Visualization**: Interactive graph exploration with Neo4j Bloom
- 🐳 **Docker Support**: Easy setup with Docker Compose

## Quick Start

### 1. Start Neo4j with Docker

```bash
docker-compose up -d
```

This will start Neo4j 5.26.0 with Bloom plugin enabled on:
- **Neo4j Browser/Bloom**: http://localhost:7474
- **Bolt Protocol**: bolt://localhost:7687

Default credentials:
- Username: `neo4j`
- Password: `password123`

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Complete Flow

```bash
cd src
python main.py
```

### 4. Run Examples

```bash
cd examples
python basic_usage.py
```

## Project Structure

```
new4jImplementation/
├── docker-compose.yml          # Neo4j Docker configuration
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── src/
│   ├── main.py                # Main workflow demonstration
│   ├── parsers/               # Document parsing module
│   │   ├── base_parser.py    # Abstract parser interface
│   │   ├── pdf_parser.py     # PDF parser
│   │   ├── excel_parser.py   # Excel parser
│   │   ├── docx_parser.py    # Word parser
│   │   ├── text_parser.py    # Text parser
│   │   └── parser_factory.py # Parser factory
│   └── neo4j_client/          # Neo4j integration module
│       ├── connection.py      # Connection manager
│       ├── graph_builder.py   # Graph construction
│       ├── query_executor.py  # Query execution
│       └── graph_retriever.py # Graph retrieval
└── examples/
    └── basic_usage.py         # Usage examples
```

## Usage Guide

### Parsing Documents

```python
from parsers import ParserFactory

# Automatic parser selection based on file extension
parser = ParserFactory.get_parser('document.pdf')
parsed_data = parser.parse()

# Access parsed content
entities = parsed_data['content']['extracted_entities']
metadata = parsed_data['metadata']
```

### Building Graphs

```python
from neo4j_client import Neo4jConnection, GraphBuilder

# Connect to Neo4j
connection = Neo4jConnection()

# Build graph from parsed document
graph_builder = GraphBuilder(connection)
doc_id = graph_builder.build_graph_from_document(parsed_data)
```

### Querying Graphs

```python
from neo4j_client import QueryExecutor

query_executor = QueryExecutor(connection)

# Get graph statistics
stats = query_executor.get_graph_statistics()

# Find nodes by label
documents = query_executor.find_nodes_by_label('Document')
persons = query_executor.find_nodes_by_label('PERSON')

# Find documents containing specific entity
docs = query_executor.find_documents_containing_entity('John Doe')

# Execute custom Cypher query
results = query_executor.execute("""
    MATCH (d:Document)-[r:CONTAINS]->(e:Entity)
    RETURN d, r, e
    LIMIT 25
""")
```

### Retrieving Graph Data

```python
from neo4j_client import GraphRetriever

graph_retriever = GraphRetriever(connection)

# Get full graph
graph = graph_retriever.get_full_graph(limit=100)

# Get subgraph around a node
subgraph = graph_retriever.get_subgraph(node_id=123, depth=2)

# Export to JSON
graph_retriever.export_to_json('output.json')

# Get visualization-friendly format
vis_data = graph_retriever.get_graph_for_visualization()
```

## Visualizing with Neo4j Bloom

Neo4j Bloom provides powerful interactive graph visualization without requiring custom code.

### Accessing Bloom

1. Open Neo4j Browser: http://localhost:7474
2. Login with credentials (neo4j/password123)
3. Click **"Bloom"** in the left sidebar or top menu

### Using Bloom

**Search and Explore:**
- Type entity names or labels in the search bar
- Example: Search for "Document" to see all documents
- Example: Search for "John Doe" to find that person

**Expand Relationships:**
- Click on any node to see its relationships
- Double-click to expand connected nodes
- Use the expand icon to show all connections

**Filters and Styling:**
- Use the filter panel to narrow results
- Customize node colors by label
- Adjust node sizes based on properties

**Perspectives:**
- Create custom perspectives for different use cases
- Save common search patterns
- Share perspectives with team members

### Useful Cypher Queries for Bloom

Run these in Neo4j Browser before switching to Bloom:

```cypher
// View all documents and their entities
MATCH (d:Document)-[r:CONTAINS]->(e:Entity)
RETURN d, r, e
LIMIT 50

// Find all PERSON entities
MATCH (p:PERSON)
RETURN p

// Find documents with most entities
MATCH (d:Document)-[:CONTAINS]->(e:Entity)
RETURN d.file_name, count(e) as entity_count
ORDER BY entity_count DESC

// Find co-occurring entities
MATCH (d:Document)-[:CONTAINS]->(e1:Entity),
      (d)-[:CONTAINS]->(e2:Entity)
WHERE e1 <> e2 AND id(e1) < id(e2)
RETURN e1.value, e2.value, d.file_name
```

## Configuration

### Environment Variables

Edit `.env` file to configure Neo4j connection:

```env
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password123
```

### Docker Compose

The `docker-compose.yml` includes:
- Neo4j 5.26.0 (UBI9 base image)
- Bloom plugin enabled
- APOC plugin for advanced procedures
- Persistent data volumes

## Graph Schema

The implementation creates the following graph structure:

**Nodes:**
- `Document`: Represents parsed documents
  - Properties: `file_name`, `file_type`, `file_size`, `file_path`
- `Entity`: Base label for all entities
  - Specific labels: `PERSON`, `ORGANIZATION`, `DATE`, `LOCATION`, `PRODUCT`
  - Properties: `value`, `type`

**Relationships:**
- `CONTAINS`: Document → Entity
  - Properties: `context` (page/paragraph/line number)

## Extending the Implementation

### Adding New Document Parsers

1. Create a new parser class inheriting from `BaseParser`
2. Implement the `parse()` method
3. Register in `ParserFactory.PARSER_MAP`

```python
from parsers.base_parser import BaseParser

class CustomParser(BaseParser):
    def parse(self):
        # Your parsing logic
        return {
            'metadata': self.get_metadata(),
            'content': {...}
        }
```

### Adding Custom Entity Types

Modify the parser's `extracted_entities` to include new types:

```python
{
    'type': 'CUSTOM_TYPE',
    'value': 'custom value',
    'additional_property': 'value'
}
```

The graph builder will automatically create nodes with the custom label.

## Troubleshooting

**Connection Failed:**
```bash
# Check if Neo4j is running
docker-compose ps

# View Neo4j logs
docker-compose logs neo4j

# Restart Neo4j
docker-compose restart neo4j
```

**Bloom Not Available:**
- Ensure you're using Neo4j Enterprise or the Bloom plugin is properly installed
- Check Docker logs for plugin loading errors

**Import Errors:**
```bash
# Ensure you're in the correct directory
cd src
python main.py

# Or use PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:./src"
python examples/basic_usage.py
```

## License

This project is provided as-is for educational and development purposes.

## Support

For Neo4j documentation:
- Neo4j Docs: https://neo4j.com/docs/
- Bloom Guide: https://neo4j.com/docs/bloom-user-guide/
- Cypher Manual: https://neo4j.com/docs/cypher-manual/
