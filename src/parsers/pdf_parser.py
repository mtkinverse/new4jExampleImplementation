"""
PDF document parser with dummy implementation.
"""
from typing import Dict, Any, List
from .base_parser import BaseParser


class PDFParser(BaseParser):
    """Parser for PDF documents."""
    
    def parse(self) -> Dict[str, Any]:
        """
        Parse PDF document and extract text and metadata.
        
        This is a dummy implementation that simulates PDF parsing.
        In a real implementation, you would use PyPDF2 or pdfplumber.
        
        Returns:
            Dictionary with parsed PDF data
        """
        metadata = self.get_metadata()
        
        # Dummy implementation - simulating PDF parsing
        dummy_content = {
            'pages': [
                {
                    'page_number': 1,
                    'text': f'This is dummy content from page 1 of {self.file_path.name}',
                    'entities': [
                        {'type': 'PERSON', 'value': 'John Doe', 'page': 1},
                        {'type': 'ORGANIZATION', 'value': 'Acme Corp', 'page': 1}
                    ]
                },
                {
                    'page_number': 2,
                    'text': f'This is dummy content from page 2 of {self.file_path.name}',
                    'entities': [
                        {'type': 'DATE', 'value': '2024-01-15', 'page': 2},
                        {'type': 'LOCATION', 'value': 'New York', 'page': 2}
                    ]
                }
            ],
            'total_pages': 2,
            'extracted_entities': [
                {'type': 'PERSON', 'value': 'John Doe'},
                {'type': 'ORGANIZATION', 'value': 'Acme Corp'},
                {'type': 'DATE', 'value': '2024-01-15'},
                {'type': 'LOCATION', 'value': 'New York'}
            ]
        }
        
        return {
            'metadata': metadata,
            'content': dummy_content
        }
    
    def extract_text(self) -> str:
        """Extract all text from the PDF."""
        parsed_data = self.parse()
        pages_text = [page['text'] for page in parsed_data['content']['pages']]
        return '\n\n'.join(pages_text)
    
    def extract_entities(self) -> List[Dict[str, Any]]:
        """Extract all entities from the PDF."""
        parsed_data = self.parse()
        return parsed_data['content']['extracted_entities']
