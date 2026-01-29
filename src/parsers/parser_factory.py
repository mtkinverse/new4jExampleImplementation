"""
Parser factory for selecting the appropriate parser based on file type.
"""
from pathlib import Path
from typing import Optional
from .base_parser import BaseParser
from .pdf_parser import PDFParser
from .excel_parser import ExcelParser
from .docx_parser import DocxParser
from .text_parser import TextParser


class ParserFactory:
    """Factory class for creating document parsers."""
    
    # Mapping of file extensions to parser classes
    PARSER_MAP = {
        '.pdf': PDFParser,
        '.xlsx': ExcelParser,
        '.xls': ExcelParser,
        '.docx': DocxParser,
        '.doc': DocxParser,
        '.txt': TextParser,
    }
    
    @classmethod
    def get_parser(cls, file_path: str) -> Optional[BaseParser]:
        """
        Get the appropriate parser for the given file.
        
        Args:
            file_path: Path to the document
            
        Returns:
            Instance of the appropriate parser, or None if unsupported
            
        Raises:
            ValueError: If file type is not supported
        """
        path = Path(file_path)
        extension = path.suffix.lower()
        
        parser_class = cls.PARSER_MAP.get(extension)
        
        if parser_class is None:
            raise ValueError(
                f"Unsupported file type: {extension}. "
                f"Supported types: {', '.join(cls.PARSER_MAP.keys())}"
            )
        
        return parser_class(file_path)
    
    @classmethod
    def get_supported_extensions(cls) -> list:
        """Get list of supported file extensions."""
        return list(cls.PARSER_MAP.keys())
    
    @classmethod
    def is_supported(cls, file_path: str) -> bool:
        """Check if the file type is supported."""
        extension = Path(file_path).suffix.lower()
        return extension in cls.PARSER_MAP
