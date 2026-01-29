"""
Excel document parser with dummy implementation.
"""
from typing import Dict, Any, List
from .base_parser import BaseParser


class ExcelParser(BaseParser):
    """Parser for Excel documents (.xlsx, .xls)."""
    
    def parse(self) -> Dict[str, Any]:
        """
        Parse Excel document and extract data from sheets.
        
        This is a dummy implementation that simulates Excel parsing.
        In a real implementation, you would use openpyxl or pandas.
        
        Returns:
            Dictionary with parsed Excel data
        """
        metadata = self.get_metadata()
        
        # Dummy implementation - simulating Excel parsing
        dummy_content = {
            'sheets': [
                {
                    'sheet_name': 'Sheet1',
                    'rows': [
                        {'row_num': 1, 'data': ['Name', 'Age', 'Department']},
                        {'row_num': 2, 'data': ['Alice Johnson', 28, 'Engineering']},
                        {'row_num': 3, 'data': ['Bob Smith', 35, 'Marketing']},
                        {'row_num': 4, 'data': ['Carol White', 42, 'Sales']}
                    ],
                    'total_rows': 4,
                    'total_columns': 3
                },
                {
                    'sheet_name': 'Sheet2',
                    'rows': [
                        {'row_num': 1, 'data': ['Product', 'Price', 'Quantity']},
                        {'row_num': 2, 'data': ['Widget A', 29.99, 150]},
                        {'row_num': 3, 'data': ['Widget B', 49.99, 75]}
                    ],
                    'total_rows': 3,
                    'total_columns': 3
                }
            ],
            'total_sheets': 2,
            'extracted_entities': [
                {'type': 'PERSON', 'value': 'Alice Johnson', 'sheet': 'Sheet1'},
                {'type': 'PERSON', 'value': 'Bob Smith', 'sheet': 'Sheet1'},
                {'type': 'PERSON', 'value': 'Carol White', 'sheet': 'Sheet1'},
                {'type': 'PRODUCT', 'value': 'Widget A', 'sheet': 'Sheet2'},
                {'type': 'PRODUCT', 'value': 'Widget B', 'sheet': 'Sheet2'}
            ]
        }
        
        return {
            'metadata': metadata,
            'content': dummy_content
        }
    
    def get_sheet_names(self) -> List[str]:
        """Get all sheet names from the Excel file."""
        parsed_data = self.parse()
        return [sheet['sheet_name'] for sheet in parsed_data['content']['sheets']]
    
    def get_sheet_data(self, sheet_name: str) -> List[Dict[str, Any]]:
        """Get data from a specific sheet."""
        parsed_data = self.parse()
        for sheet in parsed_data['content']['sheets']:
            if sheet['sheet_name'] == sheet_name:
                return sheet['rows']
        return []
