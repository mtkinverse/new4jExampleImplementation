"""
Graph builder for creating nodes and relationships in the graph database.
"""
from typing import Dict, Any, List, Optional
from .connection import Neo4jConnection


class GraphBuilder:
    """Builds graph structures from parsed documents."""
    
    def __init__(self, connection: Neo4jConnection):
        """
        Initialize graph builder.
        
        Args:
            connection: Database connection instance
        """
        self.connection = connection
    
    def create_document_node(self, metadata: Dict[str, Any]) -> str:
        """
        Create a Document node in the graph.
        
        Args:
            metadata: Document metadata
            
        Returns:
            Document node ID
        """
        query = """
        CREATE (d:Document {
            file_name: $file_name,
            file_type: $file_type,
            file_size: $file_size,
            file_path: $file_path
        })
        RETURN id(d) as node_id
        """
        
        result = self.connection.execute_query(query, metadata)
        return str(result[0]['node_id']) if result else None
    
    def create_entity_node(self, entity_type: str, entity_value: str, 
                          properties: Optional[Dict[str, Any]] = None) -> str:
        """
        Create an Entity node in the graph.
        
        Args:
            entity_type: Type of entity (PERSON, ORGANIZATION, etc.)
            entity_value: Entity value/name
            properties: Additional properties (optional)
            
        Returns:
            Entity node ID
        """
        props = properties or {}
        props['value'] = entity_value
        props['type'] = entity_type
        
        # Build SET clause for each property individually (ArcadeDB compatible)
        set_clauses = [f"e.{key} = ${key}" for key in props.keys()]
        set_statement = ", ".join(set_clauses)
        
        # Use single label 'Entity' (ArcadeDB doesn't support multiple labels)
        # Store entity_type as a property instead
        query = f"""
        MERGE (e:Entity {{value: $value}})
        SET {set_statement}
        RETURN id(e) as node_id
        """
        
        result = self.connection.execute_query(query, props)
        return str(result[0]['node_id']) if result else None
    
    def create_relationship(self, from_node_id: str, to_node_id: str, 
                          relationship_type: str, 
                          properties: Optional[Dict[str, Any]] = None):
        """
        Create a relationship between two nodes.
        
        Args:
            from_node_id: Source node ID
            to_node_id: Target node ID
            relationship_type: Type of relationship
            properties: Relationship properties (optional)
        """
        # Filter out None values from properties
        props = {k: v for k, v in (properties or {}).items() if v is not None}
        
        # Build SET clause for relationship properties (ArcadeDB compatible)
        if props:
            set_clauses = [f"r.{key} = ${key}" for key in props.keys()]
            set_statement = "SET " + ", ".join(set_clauses)
        else:
            set_statement = ""
        
        query = f"""
        MATCH (a), (b)
        WHERE id(a) = $from_id AND id(b) = $to_id
        CREATE (a)-[r:{relationship_type}]->(b)
        {set_statement}
        RETURN r
        """
        
        params = {
            'from_id': from_node_id,
            'to_id': to_node_id,
            **props
        }
        
        self.connection.execute_query(query, params)
    
    def build_graph_from_document(self, parsed_data: Dict[str, Any]) -> str:
        """
        Build a complete graph from parsed document data.
        
        Args:
            parsed_data: Parsed document data from a parser
            
        Returns:
            Document node ID
        """
        # Create document node
        doc_node_id = self.create_document_node(parsed_data['metadata'])
        
        # Extract entities from content
        entities = parsed_data['content'].get('extracted_entities', [])
        
        # Create entity nodes and relationships
        for entity in entities:
            entity_node_id = self.create_entity_node(
                entity['type'],
                entity['value'],
                {k: v for k, v in entity.items() if k not in ['type', 'value']}
            )
            
            # Only create relationship if entity was successfully created
            if entity_node_id is not None:
                # Create CONTAINS relationship from document to entity
                self.create_relationship(
                    doc_node_id,
                    entity_node_id,
                    'CONTAINS',
                    {'context': entity.get('page') or entity.get('paragraph') or entity.get('line')}
                )
        
        return doc_node_id
    
    def batch_create_nodes(self, nodes: List[Dict[str, Any]], label: str) -> List[str]:
        """
        Create multiple nodes in a batch operation.
        
        Args:
            nodes: List of node properties
            label: Node label
            
        Returns:
            List of created node IDs
        """
        # Note: ArcadeDB doesn't support SET += with maps
        # This is a simplified version that creates nodes without dynamic properties
        query = f"""
        UNWIND $nodes as node
        CREATE (n:{label})
        SET n = node
        RETURN id(n) as node_id
        """
        
        result = self.connection.execute_query(query, {'nodes': nodes})
        return [str(record['node_id']) for record in result]
    
    def clear_database(self):
        """Clear all nodes and relationships from the database."""
        query = "MATCH (n) DETACH DELETE n"
        self.connection.execute_query(query)
