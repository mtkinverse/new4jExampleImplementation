"""
Neo4j connection manager for handling database connections.
"""
import os
from typing import Optional
from neo4j import GraphDatabase, Driver, Session
from dotenv import load_dotenv


class Neo4jConnection:
    """Manages Neo4j database connections."""
    
    def __init__(self, uri: Optional[str] = None, user: Optional[str] = None, 
                 password: Optional[str] = None):
        """
        Initialize Neo4j connection.
        
        Args:
            uri: Neo4j connection URI (defaults to env variable)
            user: Neo4j username (defaults to env variable)
            password: Neo4j password (defaults to env variable)
        """
        load_dotenv()
        
        self.uri = uri or os.getenv('NEO4J_URI', 'bolt://localhost:7687')
        self.user = user or os.getenv('NEO4J_USER', 'neo4j')
        self.password = password or os.getenv('NEO4J_PASSWORD', 'password123')
        
        self._driver: Optional[Driver] = None
    
    def connect(self) -> Driver:
        """
        Establish connection to Neo4j database.
        
        Returns:
            Neo4j driver instance
        """
        if self._driver is None:
            self._driver = GraphDatabase.driver(
                self.uri,
                auth=(self.user, self.password)
            )
        return self._driver
    
    def close(self):
        """Close the database connection."""
        if self._driver is not None:
            self._driver.close()
            self._driver = None
    
    def verify_connectivity(self) -> bool:
        """
        Verify connection to Neo4j database.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            driver = self.connect()
            driver.verify_connectivity()
            return True
        except Exception as e:
            print(f"Connection failed: {e}")
            return False
    
    def get_session(self, database: str = "neo4j") -> Session:
        """
        Get a new database session.
        
        Args:
            database: Database name (default: "neo4j")
            
        Returns:
            Neo4j session instance
        """
        driver = self.connect()
        return driver.session(database=database)
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
    
    def execute_query(self, query: str, parameters: Optional[dict] = None) -> list:
        """
        Execute a Cypher query and return results.
        
        Args:
            query: Cypher query string
            parameters: Query parameters (optional)
            
        Returns:
            List of query results
        """
        with self.get_session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]
