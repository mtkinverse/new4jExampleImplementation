"""
Query executor for running Cypher queries on the graph database.
"""
from typing import Dict, Any, List, Optional
from .connection import Neo4jConnection


class QueryExecutor:
    """Executes Cypher queries and provides common query templates."""
    
    def __init__(self, connection: Neo4jConnection):
        """
        Initialize query executor.
        
        Args:
            connection: Database connection instance
        """
        self.connection = connection
    
    def execute(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Execute a custom Cypher query.
        
        Args:
            query: Cypher query string
            parameters: Query parameters (optional)
            
        Returns:
            List of query results
        """
        return self.connection.execute_query(query, parameters)
    
    def find_nodes_by_label(self, label: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Find all nodes with a specific label.
        
        Args:
            label: Node label
            limit: Maximum number of results
            
        Returns:
            List of nodes
        """
        query = f"""
        MATCH (n:{label})
        RETURN n
        LIMIT $limit
        """
        return self.execute(query, {'limit': limit})
    
    def find_node_by_property(self, label: str, property_name: str, 
                             property_value: Any) -> List[Dict[str, Any]]:
        """
        Find nodes by a specific property value.
        
        Args:
            label: Node label
            property_name: Property name
            property_value: Property value to match
            
        Returns:
            List of matching nodes
        """
        query = f"""
        MATCH (n:{label} {{{property_name}: $value}})
        RETURN n
        """
        return self.execute(query, {'value': property_value})
    
    def find_relationships(self, relationship_type: Optional[str] = None, 
                          limit: int = 100) -> List[Dict[str, Any]]:
        """
        Find relationships in the graph.
        
        Args:
            relationship_type: Type of relationship (optional)
            limit: Maximum number of results
            
        Returns:
            List of relationships with source and target nodes
        """
        if relationship_type:
            query = f"""
            MATCH (a)-[r:{relationship_type}]->(b)
            RETURN a, r, b
            LIMIT $limit
            """
        else:
            query = """
            MATCH (a)-[r]->(b)
            RETURN a, r, b
            LIMIT $limit
            """
        
        return self.execute(query, {'limit': limit})
    
    def find_path(self, start_node_id: int, end_node_id: int, 
                  max_depth: int = 5) -> List[Dict[str, Any]]:
        """
        Find paths between two nodes.
        
        Args:
            start_node_id: Starting node ID
            end_node_id: Ending node ID
            max_depth: Maximum path depth
            
        Returns:
            List of paths
        """
        query = f"""
        MATCH path = (start)-[*1..{max_depth}]-(end)
        WHERE id(start) = $start_id AND id(end) = $end_id
        RETURN path
        """
        return self.execute(query, {
            'start_id': start_node_id,
            'end_id': end_node_id
        })
    
    def find_entities_in_document(self, document_id: int) -> List[Dict[str, Any]]:
        """
        Find all entities contained in a specific document.
        
        Args:
            document_id: Document node ID
            
        Returns:
            List of entities
        """
        query = """
        MATCH (d:Document)-[r:CONTAINS]->(e:Entity)
        WHERE id(d) = $doc_id
        RETURN e, r
        """
        return self.execute(query, {'doc_id': document_id})
    
    def find_documents_containing_entity(self, entity_value: str) -> List[Dict[str, Any]]:
        """
        Find all documents that contain a specific entity.
        
        Args:
            entity_value: Entity value to search for
            
        Returns:
            List of documents
        """
        query = """
        MATCH (d:Document)-[r:CONTAINS]->(e:Entity {value: $value})
        RETURN d, r, e
        """
        return self.execute(query, {'value': entity_value})
    
    def get_graph_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the graph.
        
        Returns:
            Dictionary with graph statistics
        """
        stats = {}
        
        # Count nodes by label
        node_count_query = """
        MATCH (n)
        RETURN labels(n)[0] as label, count(n) as count
        """
        node_counts = self.execute(node_count_query)
        stats['nodes_by_label'] = {r['label']: r['count'] for r in node_counts}
        
        # Count relationships by type
        rel_count_query = """
        MATCH ()-[r]->()
        RETURN type(r) as type, count(r) as count
        """
        rel_counts = self.execute(rel_count_query)
        stats['relationships_by_type'] = {r['type']: r['count'] for r in rel_counts}
        
        # Total counts
        stats['total_nodes'] = sum(stats['nodes_by_label'].values())
        stats['total_relationships'] = sum(stats['relationships_by_type'].values())
        
        return stats
