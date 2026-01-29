"""
Graph retriever for extracting and exporting graph data.
"""
from typing import Dict, Any, List, Optional
from .connection import Neo4jConnection
from .query_executor import QueryExecutor


class GraphRetriever:
    """Retrieves and exports graph data in various formats."""
    
    def __init__(self, connection: Neo4jConnection):
        """
        Initialize graph retriever.
        
        Args:
            connection: Database connection instance
        """
        self.connection = connection
        self.query_executor = QueryExecutor(connection)
    
    def get_full_graph(self, limit: int = 1000) -> Dict[str, Any]:
        """
        Retrieve the full graph structure.
        
        Args:
            limit: Maximum number of nodes to retrieve
            
        Returns:
            Dictionary with nodes and relationships
        """
        # Get all nodes
        nodes_query = """
        MATCH (n)
        RETURN id(n) as id, labels(n) as labels, properties(n) as properties
        LIMIT $limit
        """
        nodes = self.connection.execute_query(nodes_query, {'limit': limit})
        
        # Get all relationships
        rels_query = """
        MATCH (a)-[r]->(b)
        RETURN id(a) as source, id(b) as target, type(r) as type, properties(r) as properties
        LIMIT $limit
        """
        relationships = self.connection.execute_query(rels_query, {'limit': limit})
        
        return {
            'nodes': nodes,
            'relationships': relationships
        }
    
    def get_subgraph(self, node_id: int, depth: int = 2) -> Dict[str, Any]:
        """
        Retrieve a subgraph around a specific node.
        
        Args:
            node_id: Central node ID
            depth: Depth of traversal
            
        Returns:
            Dictionary with nodes and relationships in the subgraph
        """
        query = f"""
        MATCH path = (center)-[*0..{depth}]-(connected)
        WHERE id(center) = $node_id
        WITH nodes(path) as pathNodes, relationships(path) as pathRels
        UNWIND pathNodes as n
        WITH collect(DISTINCT {{
            id: id(n),
            labels: labels(n),
            properties: properties(n)
        }}) as nodes, pathRels
        UNWIND pathRels as r
        RETURN nodes,
               collect(DISTINCT {{
                   source: id(startNode(r)),
                   target: id(endNode(r)),
                   type: type(r),
                   properties: properties(r)
               }}) as relationships
        """
        
        result = self.connection.execute_query(query, {'node_id': node_id})
        
        if result:
            return {
                'nodes': result[0]['nodes'],
                'relationships': result[0]['relationships']
            }
        return {'nodes': [], 'relationships': []}
    
    def export_to_json(self, output_file: str, limit: int = 1000):
        """
        Export graph to JSON file.
        
        Args:
            output_file: Output file path
            limit: Maximum number of nodes
        """
        import json
        
        graph_data = self.get_full_graph(limit)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(graph_data, f, indent=2, default=str)
    
    def get_graph_for_visualization(self, limit: int = 100) -> Dict[str, Any]:
        """
        Get graph data formatted for visualization tools.
        
        Args:
            limit: Maximum number of nodes
            
        Returns:
            Graph data in visualization-friendly format
        """
        graph = self.get_full_graph(limit)
        
        # Format for visualization libraries
        vis_data = {
            'nodes': [
                {
                    'id': node['id'],
                    'label': node['properties'].get('value') or 
                            node['properties'].get('file_name') or 
                            f"Node {node['id']}",
                    'group': node['labels'][0] if node['labels'] else 'Unknown',
                    'properties': node['properties']
                }
                for node in graph['nodes']
            ],
            'edges': [
                {
                    'from': rel['source'],
                    'to': rel['target'],
                    'label': rel['type'],
                    'properties': rel['properties']
                }
                for rel in graph['relationships']
            ]
        }
        
        return vis_data
    
    def get_document_graph(self, document_id: int) -> Dict[str, Any]:
        """
        Get graph data for a specific document and its entities.
        
        Args:
            document_id: Document node ID
            
        Returns:
            Document-centric graph data
        """
        query = """
        MATCH (d:Document)-[r:CONTAINS]->(e:Entity)
        WHERE id(d) = $doc_id
        RETURN d, collect({entity: e, relationship: r}) as entities
        """
        
        result = self.connection.execute_query(query, {'doc_id': document_id})
        
        if result:
            return result[0]
        return None
