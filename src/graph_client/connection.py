"""
Graph database connection manager for ArcadeDB.
Maintains backward compatibility with Neo4j interface.
"""
import os
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv

try:
    from arcadedb_python import DatabaseDao, SyncClient
except ImportError:
    # Fallback for development
    SyncClient = None
    DatabaseDao = None


class Neo4jConnection:
    """Manages ArcadeDB database connections with Neo4j-compatible interface."""
    
    def __init__(self, uri: Optional[str] = None, user: Optional[str] = None, 
                 password: Optional[str] = None):
        """
        Initialize ArcadeDB connection.
        
        Args:
            uri: Connection URI (ignored, uses ARCADEDB_HOST/PORT instead)
            user: Database username (defaults to env variable)
            password: Database password (defaults to env variable)
        """
        load_dotenv()
        
        # ArcadeDB connection parameters
        self.host = os.getenv('ARCADEDB_HOST', 'localhost')
        self.port = int(os.getenv('ARCADEDB_PORT', '2480'))
        self.user = user or os.getenv('ARCADEDB_USER', 'root')
        self.password = password or os.getenv('ARCADEDB_PASSWORD', 'playwithdata')
        self.database = os.getenv('ARCADEDB_DATABASE', 'graph_db')
        
        self._client: Optional[Any] = None
        self._db: Optional[Any] = None
    
    def connect(self):
        """
        Establish connection to ArcadeDB database.
        
        Returns:
            Database connection instance
        """
        if self._client is None:
            # Create sync client
            self._client = SyncClient(
                host=self.host,
                port=self.port,
                username=self.user,
                password=self.password
            )
            
            # Create database if it doesn't exist
            try:
                if not DatabaseDao.exists(self._client, self.database):
                    self._db = DatabaseDao.create(self._client, self.database)
                else:
                    self._db = DatabaseDao(self._client, self.database)
            except Exception as e:
                print(f"Database creation/connection error: {e}")
                raise ConnectionError(f"Failed to create/connect to database: {self.database}")
            
        return self._client
    
    def close(self):
        """Close the database connection."""
        if self._client is not None:
            # SyncClient doesn't require explicit close in current version
            self._client = None
            self._db = None
    
    def verify_connectivity(self) -> bool:
        """
        Verify connection to ArcadeDB database.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            self.connect()
            return self._db is not None
        except Exception as e:
            print(f"Connection failed: {e}")
            return False
    
    def get_session(self, database: str = None):
        """
        Get a database session (returns DatabaseDao instance).
        
        Args:
            database: Database name (ignored, uses configured database)
            
        Returns:
            DatabaseDao instance
        """
        self.connect()
        return self._db
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
    
    def execute_query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Execute a Cypher query and return results.
        
        Args:
            query: Cypher query string
            parameters: Query parameters (optional)
            
        Returns:
            List of query results
        """
        self.connect()
        
        # Determine if this is a command (CREATE, MERGE, DELETE, etc.) or query (MATCH, RETURN)
        query_upper = query.strip().upper()
        is_command = any(query_upper.startswith(cmd) for cmd in 
                        ['CREATE', 'MERGE', 'DELETE', 'DROP', 'INSERT', 'UPDATE', 'SET'])
        
        try:
            # Execute query
            result = self._db.query(
                language="cypher",
                command=query,
                is_command=is_command,
                params=parameters or {}
            )
            
            # Handle result format
            if isinstance(result, dict) and 'result' in result:
                results = result['result']
            elif isinstance(result, list):
                results = result
            else:
                results = []
            
            # Process results to handle ArcadeDB-specific formats
            processed_results = []
            for record in results:
                if isinstance(record, dict):
                    processed_record = {}
                    for key, value in record.items():
                        # Handle node_id which might be in RID format (#1:0)
                        if key == 'node_id' and isinstance(value, str) and value.startswith('#'):
                            # Keep RID as string for ArcadeDB
                            processed_record[key] = value
                        else:
                            processed_record[key] = value
                    processed_results.append(processed_record)
                else:
                    processed_results.append(record)
            
            return processed_results
                
        except Exception as e:
            print(f"Query execution error: {e}")
            print(f"Query: {query}")
            return []
