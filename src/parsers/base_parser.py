"""
Base parser interface for document parsing.
All document parsers should inherit from this base class.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from pathlib import Path


class BaseParser(ABC):
    """Abstract base class for document parsers."""
    
    def __init__(self, file_path: str):
        """
        Initialize the parser with a file path.
        
        Args:
            file_path: Path to the document to parse
        """
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
    
    @abstractmethod
    def parse(self) -> Dict[str, Any]:
        """
        Parse the document and return structured data.
        
        Returns:
            Dictionary containing parsed data with the following structure:
            {
                'metadata': {
                    'file_name': str,
                    'file_type': str,
                    'file_size': int,
                    ...
                },
                'content': {
                    'text': str or List[str],
                    'entities': List[Dict],
                    ...
                }
            }
        """
        pass
    
    def get_metadata(self) -> Dict[str, Any]:
        """
        Get basic file metadata.
        
        Returns:
            Dictionary with file metadata
        """
        return {
            'file_name': self.file_path.name,
            'file_type': self.file_path.suffix,
            'file_size': self.file_path.stat().st_size,
            'file_path': str(self.file_path.absolute())
        }
