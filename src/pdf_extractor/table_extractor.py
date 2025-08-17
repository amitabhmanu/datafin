"""
Table Extractor Module - Identifies and extracts tabular data from PDF text
"""

import re
import csv
import json
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

@dataclass
class TableData:
    """Represents extracted table data"""
    headers: List[str]
    rows: List[List[str]]
    confidence: float
    metadata: Dict[str, Any]

class TableExtractor:
    """
    Identifies and extracts tabular data from PDF text.
    Uses heuristics to detect table regions and extract structured data.
    """
    
    def __init__(self):
        """Initialize the table extractor."""
        pass
    
    def identify_table_regions(self, text_blocks: List[str]) -> List[Dict[str, Any]]:
        """
        Identify potential table regions in text blocks.
        
        Args:
            text_blocks: List of text strings from PDF
            
        Returns:
            List of potential table regions with metadata
        """
        table_regions = []
        
        for i, block in enumerate(text_blocks):
            if self._is_likely_table(block):
                table_regions.append({
                    'block_index': i,
                    'text': block,
                    'confidence': self._calculate_table_confidence(block),
                    'metadata': self._extract_table_metadata(block)
                })
        
        return table_regions
    
    def extract_table_from_text(self, text: str) -> Optional[TableData]:
        """
        Extract table data from text that appears to be tabular.
        
        Args:
            text: Text that may contain table data
            
        Returns:
            TableData object if table is found, None otherwise
        """
        if not self._is_likely_table(text):
            return None
        
        try:
            # Try to extract headers and rows
            headers, rows = self._parse_table_structure(text)
            
            if headers and rows:
                confidence = self._calculate_table_confidence(text)
                metadata = self._extract_table_metadata(text)
                
                return TableData(
                    headers=headers,
                    rows=rows,
                    confidence=confidence,
                    metadata=metadata
                )
        
        except Exception as e:
            # If parsing fails, return None
            return None
        
        return None
    
    def extract_tables_from_all_pages(self, pdf_doc: Any) -> List[TableData]:
        """
        Extract tables from all pages in a PDF document.
        
        Args:
            pdf_doc: PDF document object (PyPDF2 or pymupdf document)
            
        Returns:
            List of TableData objects from all pages
        """
        try:
            all_tables = []
            
            # Debug: Log all attributes of the PDF document
            print(f"🔍 DEBUG: Table extractor - PDF document type: {type(pdf_doc).__name__}")
            print(f"🔍 DEBUG: Table extractor - PDF document attributes:")
            for attr in ['page_count', 'pages', '__getitem__', '__len__']:
                has_attr = hasattr(pdf_doc, attr)
                print(f"   - has {attr}: {has_attr}")
                if has_attr:
                    attr_value = getattr(pdf_doc, attr)
                    print(f"     - {attr} type: {type(attr_value).__name__}")
                    if attr == 'page_count' and has_attr:
                        try:
                            count = pdf_doc.page_count
                            print(f"     - page_count value: {count}")
                        except Exception as e:
                            print(f"     - page_count error: {e}")
                    elif attr == 'pages' and has_attr:
                        try:
                            pages_attr = pdf_doc.pages
                            print(f"     - pages type: {type(pages_attr).__name__}")
                            if callable(pages_attr):
                                print(f"     - pages is callable: {callable(pages_attr)}")
                        except Exception as e:
                            print(f"     - pages error: {e}")
            
            # Handle different PDF document types - check pymupdf first
            if hasattr(pdf_doc, 'page_count') and hasattr(pdf_doc, '__getitem__'):
                # pymupdf document - has page_count and supports indexing
                try:
                    page_count = pdf_doc.page_count
                    print(f"🔍 DEBUG: Processing pymupdf document with {page_count} pages for tables")
                    for page_num in range(page_count):
                        page = pdf_doc[page_num]
                        
                        # Extract text from page
                        if hasattr(page, 'get_text'):
                            page_text = page.get_text()
                        else:
                            page_text = str(page)
                        
                        # Look for table regions in the text
                        table_regions = self.identify_table_regions([page_text])
                        
                        # Extract tables from identified regions
                        for region in table_regions:
                            table_data = self.extract_table_from_text(region['text'])
                            if table_data:
                                all_tables.append(table_data)
                except Exception as e:
                    print(f"🔍 DEBUG: Error iterating pymupdf pages in table extractor: {e}")
                    # Fallback to single page
                    if hasattr(pdf_doc, 'get_text'):
                        page_text = pdf_doc.get_text()
                    else:
                        page_text = str(pdf_doc)
                    
                    table_regions = self.identify_table_regions([page_text])
                    for region in table_regions:
                        table_data = self.extract_table_from_text(region['text'])
                        if table_data:
                            all_tables.append(table_data)
                            
            elif hasattr(pdf_doc, 'pages') and callable(getattr(pdf_doc, 'pages', None)):
                # PyPDF2 document - pages is a property that returns a list
                try:
                    pages_list = pdf_doc.pages
                    for page_num, page in enumerate(pages_list):
                        # Extract text from page first
                        if hasattr(page, 'extract_text'):
                            page_text = page.extract_text()
                        else:
                            page_text = str(page)
                        
                        # Look for table regions in the text
                        table_regions = self.identify_table_regions([page_text])
                        
                        # Extract tables from identified regions
                        for region in table_regions:
                            table_data = self.extract_table_from_text(region['text'])
                            if table_data:
                                all_tables.append(table_data)
                except Exception as e:
                    print(f"🔍 DEBUG: Error iterating PyPDF2 pages in table extractor: {e}")
                    # Fallback to single page
                    if hasattr(pdf_doc, 'extract_text'):
                        page_text = pdf_doc.extract_text()
                    else:
                        page_text = str(pdf_doc)
                    
                    table_regions = self.identify_table_regions([page_text])
                    for region in table_regions:
                        table_data = self.extract_table_from_text(region['text'])
                        if table_data:
                            all_tables.append(table_data)
                            
            elif hasattr(pdf_doc, '__len__') and not callable(pdf_doc.__len__):
                # Object with length but not callable (like a list)
                try:
                    for page_num in range(len(pdf_doc)):
                        page = pdf_doc[page_num]
                        
                        # Extract text from page
                        if hasattr(page, 'get_text'):
                            page_text = page.get_text()
                        elif hasattr(page, 'extract_text'):
                            page_text = page.extract_text()
                        else:
                            page_text = str(page)
                        
                        # Look for table regions in the text
                        table_regions = self.identify_table_regions([page_text])
                        
                        # Extract tables from identified regions
                        for region in table_regions:
                            table_data = self.extract_table_from_text(region['text'])
                            if table_data:
                                all_tables.append(table_data)
                except Exception as e:
                    print(f"🔍 DEBUG: Error iterating object with length in table extractor: {e}")
                    # Fallback to single page
                    if hasattr(pdf_doc, 'get_text'):
                        page_text = pdf_doc.get_text()
                    elif hasattr(pdf_doc, 'extract_text'):
                        page_text = pdf_doc.extract_text()
                    else:
                        page_text = str(pdf_doc)
                    
                    table_regions = self.identify_table_regions([page_text])
                    for region in table_regions:
                        table_data = self.extract_table_from_text(region['text'])
                        if table_data:
                            all_tables.append(table_data)
            else:
                # Single page or unknown format - try to extract as single page
                print(f"🔍 DEBUG: Treating as single page document for table extraction")
                if hasattr(pdf_doc, 'extract_text'):
                    page_text = pdf_doc.extract_text()
                elif hasattr(pdf_doc, 'get_text'):
                    page_text = pdf_doc.get_text()
                else:
                    page_text = str(pdf_doc)
                
                # Look for table regions in the text
                table_regions = self.identify_table_regions([page_text])
                
                # Extract tables from identified regions
                for region in table_regions:
                    table_data = self.extract_table_from_text(region['text'])
                    if table_data:
                        all_tables.append(table_data)
            
            print(f"🔍 DEBUG: Total tables extracted: {len(all_tables)}")
            return all_tables
            
        except Exception as e:
            print(f"🔍 DEBUG: Exception in extract_tables_from_all_pages: {e}")
            import traceback
            print(f"🔍 DEBUG: Full traceback: {traceback.format_exc()}")
            # Return empty list on error
            return []
    
    def _is_likely_table(self, text: str) -> bool:
        """
        Determine if text is likely to contain table data for financial documents.
        
        Args:
            text: Text to analyze
            
        Returns:
            True if text appears to be tabular
        """
        if not text or len(text.strip()) < 10:
            return False
        
        lines = text.split('\n')
        if len(lines) < 2:
            return False
        
        # Enhanced detection for financial documents
        
        # Check for financial table keywords
        financial_keywords = [
            'Date', 'Amount', 'Balance', 'Transaction', 'Credit', 'Debit',
            'Interest', 'Principal', 'Account', 'Statement', 'Period',
            'Opening', 'Closing', 'Deposit', 'Withdrawal', 'Fee', 'Tax'
        ]
        
        if any(keyword in text for keyword in financial_keywords):
            return True
        
        # Check for consistent number patterns (typical in financial tables)
        number_lines = 0
        for line in lines[:5]:  # Check first 5 lines
            if re.search(r'\d+\.?\d*', line):  # Contains numbers
                number_lines += 1
        
        if number_lines >= 3:  # If most lines contain numbers, likely a table
            return True
        
        # Check for currency patterns
        if re.search(r'Rs\.?\s*\d+|[\$\€\£]\s*\d+', text):
            return True
        
        # Check for consistent spacing patterns (column alignment)
        if len(lines) >= 3:
            # Look for consistent spacing that suggests columns
            space_patterns = []
            for line in lines[:3]:
                spaces = [len(space) for space in re.findall(r'\s+', line)]
                if spaces:
                    space_patterns.append(spaces)
            
            if len(space_patterns) >= 2:
                return True
        
        # Check for delimiter patterns
        if any('|' in line for line in lines[:3]):
            return True
        
        # Check for tab-separated content
        if '\t' in text:
            return True
        
        # Check for bank statement specific patterns
        if self._looks_like_bank_statement_table(text):
            return True
        
        # Check for consistent column patterns
        column_patterns = self._analyze_column_patterns(lines)
        
        # Check for common table indicators
        has_consistent_spacing = column_patterns['consistent_spacing']
        has_multiple_columns = column_patterns['column_count'] > 1
        has_aligned_content = column_patterns['aligned_content']
        
        # Text is likely a table if it has consistent spacing and multiple columns
        return has_consistent_spacing and has_multiple_columns and has_aligned_content
    
    def _looks_like_bank_statement_table(self, text: str) -> bool:
        """
        Check if text looks like a bank statement table.
        
        Args:
            text: Text to analyze
            
        Returns:
            True if text appears to be a bank statement table
        """
        lines = text.split('\n')
        if len(lines) < 3:
            return False
        
        # Look for bank statement headers
        header_indicators = ['DATE', 'MODE', 'PARTICULARS', 'DEPOSITS', 'WITHDRAWALS', 'BALANCE']
        header_line = lines[0].upper()
        
        # Check if first line contains multiple header indicators
        header_matches = sum(1 for indicator in header_indicators if indicator in header_line)
        if header_matches >= 3:  # At least 3 header columns
            return True
        
        # Check for consistent date patterns in subsequent lines
        date_pattern = r'\d{2}-\d{2}-\d{4}'  # DD-MM-YYYY format
        date_lines = 0
        
        for line in lines[1:6]:  # Check first 5 data lines
            if re.search(date_pattern, line):
                date_lines += 1
        
        # If we have multiple lines with dates, it's likely a table
        if date_lines >= 2:
            return True
        
        # Check for consistent spacing patterns that suggest columns
        space_patterns = []
        for line in lines[:5]:
            # Find sequences of 2 or more spaces
            spaces = re.findall(r'\s{2,}', line)
            if spaces:
                space_patterns.append([len(space) for space in spaces])
        
        # If we have consistent spacing patterns, it might be a table
        if len(space_patterns) >= 3 and len(set(map(tuple, space_patterns))) <= 3:
            return True
        
        return False
    
    def _analyze_column_patterns(self, lines: List[str]) -> Dict[str, Any]:
        """
        Analyze text lines for column patterns.
        
        Args:
            lines: List of text lines
            
        Returns:
            Dictionary with column analysis results
        """
        if not lines:
            return {
                'consistent_spacing': False,
                'column_count': 0,
                'aligned_content': False
            }
        
        # Analyze spacing patterns in the first few lines
        sample_lines = lines[:min(5, len(lines))]
        space_patterns = []
        
        for line in sample_lines:
            # Find sequences of spaces that might indicate column boundaries
            spaces = re.findall(r'\s{2,}', line)
            if spaces:
                space_patterns.append([len(space) for space in spaces])
        
        if not space_patterns:
            return {
                'consistent_spacing': False,
                'column_count': 1,
                'aligned_content': False
            }
        
        # Check if spacing patterns are consistent
        consistent_spacing = len(set(map(tuple, space_patterns))) <= 2
        
        # Estimate column count based on space patterns
        max_spaces = max([len(pattern) for pattern in space_patterns]) if space_patterns else 0
        estimated_columns = max_spaces + 1
        
        # Check if content appears to be aligned
        aligned_content = self._check_content_alignment(lines)
        
        return {
            'consistent_spacing': consistent_spacing,
            'column_count': estimated_columns,
            'aligned_content': aligned_content
        }
    
    def _check_content_alignment(self, lines: List[str]) -> bool:
        """
        Check if content in lines appears to be aligned.
        
        Args:
            lines: List of text lines
            
        Returns:
            True if content appears aligned
        """
        if len(lines) < 2:
            return False
        
        # Look for lines that start with similar patterns
        first_chars = []
        for line in lines[:5]:  # Check first 5 lines
            stripped = line.strip()
            if stripped:
                first_chars.append(stripped[0])
        
        # If we have consistent starting characters, content might be aligned
        unique_first_chars = len(set(first_chars))
        return unique_first_chars <= 2  # Allow for some variation
    
    def _parse_table_structure(self, text: str) -> Tuple[List[str], List[List[str]]]:
        """
        Parse table text into headers and rows.
        
        Args:
            text: Table text
            
        Returns:
            Tuple of (headers, rows)
        """
        lines = text.split('\n')
        if len(lines) < 2:
            return [], []
        
        # Check if this looks like a bank statement table
        if self._looks_like_bank_statement_table(text):
            return self._parse_bank_statement_table(lines)
        
        # Assume first line contains headers
        headers = self._split_line_into_columns(lines[0])
        
        # Remaining lines are data rows
        rows = []
        for line in lines[1:]:
            if line.strip():  # Skip empty lines
                row_data = self._split_line_into_columns(line)
                if row_data:  # Only add non-empty rows
                    rows.append(row_data)
        
        return headers, rows
    
    def _parse_bank_statement_table(self, lines: List[str]) -> Tuple[List[str], List[List[str]]]:
        """
        Parse bank statement table with consistent column structure.
        
        Args:
            lines: Table lines
            
        Returns:
            Tuple of (headers, rows)
        """
        if len(lines) < 2:
            return [], []
        
        # Define expected headers for bank statements
        expected_headers = ['DATE', 'MODE', 'PARTICULARS', 'DEPOSITS', 'WITHDRAWALS', 'BALANCE']
        
        # Find the header line (usually contains DATE, MODE, etc.)
        header_line_index = 0
        for i, line in enumerate(lines):
            line_upper = line.upper()
            if any(header in line_upper for header in expected_headers):
                header_line_index = i
                break
        
        # Extract headers from the identified header line
        headers = self._split_line_into_columns(lines[header_line_index])
        
        # Clean up headers (remove extra spaces, normalize)
        cleaned_headers = []
        for header in headers:
            cleaned_header = header.strip().upper()
            if cleaned_header:
                cleaned_headers.append(cleaned_header)
        
        # If we couldn't find proper headers, use default ones
        if len(cleaned_headers) < 3:
            cleaned_headers = expected_headers[:len(headers)]
        
        # Extract data rows (lines after header)
        rows = []
        for line in lines[header_line_index + 1:]:
            if line.strip():
                row_data = self._split_line_into_columns(line)
                if len(row_data) >= 3:  # At least 3 columns (date, mode, particulars)
                    # Pad row if it's shorter than headers
                    while len(row_data) < len(cleaned_headers):
                        row_data.append("")
                    # Truncate if longer than headers
                    row_data = row_data[:len(cleaned_headers)]
                    rows.append(row_data)
        
        return cleaned_headers, rows
    
    def _split_line_into_columns(self, line: str) -> List[str]:
        """
        Split a line of text into columns based on spacing.
        
        Args:
            line: Text line to split
            
        Returns:
            List of column values
        """
        if not line.strip():
            return []
        
        # Split on multiple spaces (2 or more)
        columns = re.split(r'\s{2,}', line.strip())
        
        # Clean up columns
        cleaned_columns = []
        for col in columns:
            cleaned_col = col.strip()
            if cleaned_col:
                cleaned_columns.append(cleaned_col)
        
        return cleaned_columns
    
    def _calculate_table_confidence(self, text: str) -> float:
        """
        Calculate confidence that text contains table data.
        
        Args:
            text: Text to analyze
            
        Returns:
            Confidence score (0.0 to 1.0)
        """
        base_confidence = 0.5
        
        lines = text.split('\n')
        if len(lines) < 2:
            return 0.0
        
        # Increase confidence for more lines
        if len(lines) >= 5:
            base_confidence += 0.2
        elif len(lines) >= 3:
            base_confidence += 0.1
        
        # Check for consistent spacing
        column_patterns = self._analyze_column_patterns(lines)
        if column_patterns['consistent_spacing']:
            base_confidence += 0.2
        
        # Check for aligned content
        if column_patterns['aligned_content']:
            base_confidence += 0.1
        
        # Check for numeric content (common in tables)
        if re.search(r'\d', text):
            base_confidence += 0.1
        
        return min(1.0, base_confidence)
    
    def _extract_table_metadata(self, text: str) -> Dict[str, Any]:
        """
        Extract metadata about the table.
        
        Args:
            text: Table text
            
        Returns:
            Dictionary of metadata
        """
        lines = text.split('\n')
        
        metadata = {
            'line_count': len(lines),
            'total_length': len(text),
            'has_numbers': bool(re.search(r'\d', text)),
            'has_currency': bool(re.search(r'[\$€£¥₹]', text)),
            'has_dates': bool(re.search(r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}', text)),
            'estimated_columns': 0
        }
        
        # Estimate column count
        if lines:
            column_patterns = self._analyze_column_patterns(lines)
            metadata['estimated_columns'] = column_patterns['column_count']
        
        return metadata
    
    def merge_compatible_tables(self, tables: List[TableData]) -> List[TableData]:
        """
        Merge tables that have compatible structures.
        
        Args:
            tables: List of TableData objects
            
        Returns:
            List of merged TableData objects
        """
        if len(tables) <= 1:
            return tables
        
        # Group tables by header similarity
        table_groups = {}
        
        for table in tables:
            header_key = tuple(sorted(table.headers))
            if header_key not in table_groups:
                table_groups[header_key] = []
            table_groups[header_key].append(table)
        
        # Merge tables in each group
        merged_tables = []
        
        for header_key, table_group in table_groups.items():
            if len(table_group) == 1:
                merged_tables.append(table_group[0])
            else:
                # Merge multiple tables with same headers
                merged_table = self._merge_table_group(table_group)
                merged_tables.append(merged_table)
        
        return merged_tables
    
    def _merge_table_group(self, tables: List[TableData]) -> TableData:
        """
        Merge a group of tables with compatible headers.
        
        Args:
            tables: List of TableData objects with same headers
            
        Returns:
            Merged TableData object
        """
        if not tables:
            raise ValueError("Cannot merge empty table group")
        
        if len(tables) == 1:
            return tables[0]
        
        # Use headers from first table
        headers = tables[0].headers
        
        # Combine all rows
        all_rows = []
        for table in tables:
            all_rows.extend(table.rows)
        
        # Calculate average confidence
        total_confidence = sum(table.confidence for table in tables)
        avg_confidence = total_confidence / len(tables)
        
        # Combine metadata
        combined_metadata = {
            'merged_from': len(tables),
            'total_rows': len(all_rows),
            'source_tables': [table.metadata for table in tables]
        }
        
        return TableData(
            headers=headers,
            rows=all_rows,
            confidence=avg_confidence,
            metadata=combined_metadata
        )
    
    def export_to_csv(self, table: TableData, file_path: str) -> bool:
        """
        Export table data to CSV file.
        
        Args:
            table: TableData object to export
            file_path: Path for output CSV file
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write headers
                writer.writerow(table.headers)
                
                # Write rows
                for row in table.rows:
                    writer.writerow(row)
            
            return True
            
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    def export_to_json(self, table: TableData, file_path: str) -> bool:
        """
        Export table data to JSON file.
        
        Args:
            table: TableData object to export
            file_path: Path for output JSON file
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            export_data = {
                'headers': table.headers,
                'rows': table.rows,
                'confidence': table.confidence,
                'metadata': table.metadata
            }
            
            with open(file_path, 'w', encoding='utf-8') as jsonfile:
                json.dump(export_data, jsonfile, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"Error exporting to JSON: {e}")
            return False
