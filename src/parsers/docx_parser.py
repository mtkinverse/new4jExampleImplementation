"""
Word/DOCX document parser with dummy implementation.
"""
from typing import Dict, Any, List
from .base_parser import BaseParser


class DocxParser(BaseParser):
    """Parser for Word documents (.docx)."""
    
    def parse(self) -> Dict[str, Any]:
        """
        Parse Word document and extract paragraphs and metadata.
        
        This is a dummy implementation that simulates DOCX parsing.
        In a real implementation, you would use python-docx.
        
        Returns:
            Dictionary with parsed Word document data
        """
        metadata = self.get_metadata()
        
        # Dummy implementation - simulating DOCX parsing
        dummy_content = {
            'paragraphs': [
                {
                    'index': 0,
                    'text': 'Introduction to Document Processing',
                    'style': 'Heading 1'
                },
                {
                    'index': 1,
                    'text': 'This document demonstrates the parsing capabilities of our system.',
                    'style': 'Normal'
                },
                {
                    'index': 2,
                    'text': 'Key Features',
                    'style': 'Heading 2'
                },
                {
                    'index': 3,
                    'text': 'Our system can extract entities like John Doe from Acme Corporation.',
                    'style': 'Normal'
                },
                {
                    'index': 4,
                    'text': 'The meeting is scheduled for January 15, 2024 in San Francisco.',
                    'style': 'Normal'
                }
            ],
            'total_paragraphs': 5,
            'extracted_entities': [
                {'type': 'PERSON', 'value': 'John Doe', 'paragraph': 3},
                {'type': 'ORGANIZATION', 'value': 'Acme Corporation', 'paragraph': 3},
                {'type': 'DATE', 'value': 'January 15, 2024', 'paragraph': 4},
                {'type': 'LOCATION', 'value': 'San Francisco', 'paragraph': 4}
            ],
            'headings': [
                {'level': 1, 'text': 'Introduction to Document Processing'},
                {'level': 2, 'text': 'Key Features'}
            ]
        }
        
        return {
            'metadata': metadata,
            'content': dummy_content
        }
    
    def extract_text(self) -> str:
        """Extract all text from the document."""
        parsed_data = self.parse()
        paragraphs_text = [p['text'] for p in parsed_data['content']['paragraphs']]
        return '\n\n'.join(paragraphs_text)
    
    def extract_headings(self) -> List[Dict[str, Any]]:
        """Extract all headings from the document."""
        parsed_data = self.parse()
        return parsed_data['content']['headings']
