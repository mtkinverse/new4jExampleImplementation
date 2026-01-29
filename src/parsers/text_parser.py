"""
Text file parser with dummy implementation.
"""
from typing import Dict, Any, List
from .base_parser import BaseParser


class TextParser(BaseParser):
    """Parser for plain text files (.txt)."""
    
    def parse(self) -> Dict[str, Any]:
        """
        Parse text file and extract content.
        
        This is a dummy implementation that simulates text parsing.
        
        Returns:
            Dictionary with parsed text data
        """
        metadata = self.get_metadata()
        
        # Dummy implementation - simulating text file parsing
        dummy_content = {
            'lines': [
                'Meeting Notes - Q1 Planning',
                '',
                'Attendees: Alice Johnson, Bob Smith, Carol White',
                'Date: January 15, 2024',
                'Location: Conference Room A',
                '',
                'Agenda:',
                '1. Review Q4 results',
                '2. Discuss Q1 objectives',
                '3. Budget allocation',
                '',
                'Action Items:',
                '- Alice: Prepare Q4 report by Jan 20',
                '- Bob: Schedule follow-up meeting',
                '- Carol: Review budget proposals'
            ],
            'total_lines': 15,
            'word_count': 52,
            'extracted_entities': [
                {'type': 'PERSON', 'value': 'Alice Johnson', 'line': 2},
                {'type': 'PERSON', 'value': 'Bob Smith', 'line': 2},
                {'type': 'PERSON', 'value': 'Carol White', 'line': 2},
                {'type': 'DATE', 'value': 'January 15, 2024', 'line': 3},
                {'type': 'LOCATION', 'value': 'Conference Room A', 'line': 4}
            ]
        }
        
        return {
            'metadata': metadata,
            'content': dummy_content
        }
    
    def extract_text(self) -> str:
        """Extract all text from the file."""
        parsed_data = self.parse()
        return '\n'.join(parsed_data['content']['lines'])
    
    def get_line_count(self) -> int:
        """Get the total number of lines."""
        parsed_data = self.parse()
        return parsed_data['content']['total_lines']
