"""
Text Extractor Module - Extracts text from PDF pages while preserving structure
"""

import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class TextBlock:
    """Represents a block of text with its properties"""
    text: str
    block_type: str  # 'paragraph', 'heading', 'list_item', 'table', 'unknown'
    confidence: float  # 0.0 to 1.0
    metadata: Dict[str, Any]  # Additional metadata like font size, position, etc.

class TextExtractor:
    """
    Extracts text from PDF pages while attempting to preserve structural information.
    Supports both PyPDF2 and pymupdf page objects.
    """
    
    def __init__(self):
        """Initialize the text extractor."""
        pass
    
    def extract_text_from_page(self, page: Any, page_num: int = 0) -> List[TextBlock]:
        """
        Extract text from a single PDF page.
        
        Args:
            page: PDF page object (PyPDF2 or pymupdf page)
            page_num: Page number for reference
            
        Returns:
            List of TextBlock objects
        """
        try:
            # Extract raw text from the page
            raw_text = self._extract_text_from_page_object(page)
            
            if not raw_text or raw_text.strip() == "":
                return []
            
            # Split text into blocks and classify them
            text_blocks = self._split_into_blocks(raw_text)
            classified_blocks = self._classify_blocks(text_blocks)
            
            return classified_blocks
            
        except Exception as e:
            # Return a single block with error information
            return [TextBlock(
                text=f"Error extracting text from page {page_num}: {str(e)}",
                block_type="error",
                confidence=0.0,
                metadata={"page_num": page_num, "error": str(e)}
            )]
    
    def extract_text_from_all_pages(self, pdf_doc: Any) -> List[TextBlock]:
        """
        Extract text from all pages in a PDF document.
        
        Args:
            pdf_doc: PDF document object (PyPDF2 or pymupdf document)
            
        Returns:
            List of TextBlock objects from all pages
        """
        try:
            all_text_blocks = []
            
            # Debug: Log all attributes of the PDF document
            print(f"🔍 DEBUG: PDF document type: {type(pdf_doc).__name__}")
            print(f"🔍 DEBUG: PDF document attributes:")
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
                    print(f"🔍 DEBUG: Processing pymupdf document with {page_count} pages")
                    for page_num in range(page_count):
                        page = pdf_doc[page_num]
                        page_blocks = self.extract_text_from_page(page, page_num)
                        all_text_blocks.extend(page_blocks)
                except Exception as e:
                    print(f"🔍 DEBUG: Error iterating pymupdf pages: {e}")
                    # Fallback to single page
                    page_blocks = self.extract_text_from_page(pdf_doc, 0)
                    all_text_blocks.extend(page_blocks)
                    
            elif hasattr(pdf_doc, 'pages') and callable(getattr(pdf_doc, 'pages', None)):
                # PyPDF2 document - pages is a property that returns a list
                try:
                    pages_list = pdf_doc.pages
                    for page_num, page in enumerate(pages_list):
                        page_blocks = self.extract_text_from_page(page, page_num)
                        all_text_blocks.extend(page_blocks)
                except Exception as e:
                    print(f"🔍 DEBUG: Error iterating PyPDF2 pages: {e}")
                    # Fallback to single page
                    page_blocks = self.extract_text_from_page(pdf_doc, 0)
                    all_text_blocks.extend(page_blocks)
                    
            elif hasattr(pdf_doc, '__len__') and not callable(pdf_doc.__len__):
                # Object with length but not callable (like a list)
                try:
                    for page_num in range(len(pdf_doc)):
                        page = pdf_doc[page_num]
                        page_blocks = self.extract_text_from_page(page, page_num)
                        all_text_blocks.extend(page_blocks)
                except Exception as e:
                    print(f"🔍 DEBUG: Error iterating object with length: {e}")
                    # Fallback to single page
                    page_blocks = self.extract_text_from_page(pdf_doc, 0)
                    all_text_blocks.extend(page_blocks)
            else:
                # Single page or unknown format - try to extract as single page
                print(f"🔍 DEBUG: Treating as single page document")
                page_blocks = self.extract_text_from_page(pdf_doc, 0)
                all_text_blocks.extend(page_blocks)
            
            print(f"🔍 DEBUG: Total text blocks extracted: {len(all_text_blocks)}")
            return all_text_blocks
            
        except Exception as e:
            print(f"🔍 DEBUG: Exception in extract_text_from_all_pages: {e}")
            import traceback
            print(f"🔍 DEBUG: Full traceback: {traceback.format_exc()}")
            # Return a single block with error information
            return [TextBlock(
                text=f"Error extracting text from all pages: {str(e)}",
                block_type="error",
                confidence=0.0,
                metadata={"error": str(e)}
            )]
    
    def _extract_text_from_page_object(self, page: Any) -> str:
        """
        Extract text from a page object, handling both PyPDF2 and pymupdf.
        
        Args:
            page: PDF page object
            
        Returns:
            Extracted text as string
        """
        try:
            # Try pymupdf first (better text extraction)
            if hasattr(page, 'get_text'):
                # Try standard text extraction first
                text = page.get_text()
                
                # If standard method returns empty text, try alternatives
                if not text or text.strip() == "":
                    # Try raw text extraction with explicit method
                    try:
                        raw_text = page.get_text("text")
                        if raw_text and raw_text.strip():
                            text = raw_text
                    except:
                        pass
                    
                    # If still empty, try words extraction (often works better with encrypted PDFs)
                    if not text or text.strip() == "":
                        try:
                            words = page.get_text("words")
                            if words and isinstance(words, list) and len(words) > 0:
                                # Extract text from words array
                                text_parts = []
                                for word in words:
                                    if isinstance(word, dict) and 'text' in word:
                                        text_parts.append(word['text'])
                                if text_parts:
                                    text = ' '.join(text_parts)
                        except:
                            pass
                    
                    # If still empty, try JSON extraction for structured data
                    if not text or text.strip() == "":
                        try:
                            json_data = page.get_text("json")
                            if json_data and isinstance(json_data, dict) and 'blocks' in json_data:
                                # Extract text from JSON blocks
                                text_parts = []
                                for block in json_data['blocks']:
                                    if isinstance(block, dict) and 'text' in block:
                                        text_parts.append(block['text'])
                                if text_parts:
                                    text = ' '.join(text_parts)
                        except:
                            pass
                
                return text
            # Fallback to PyPDF2
            elif hasattr(page, 'extract_text'):
                return page.extract_text()
            else:
                raise Exception("Unsupported page object type")
        except Exception as e:
            raise Exception(f"Failed to extract text from page: {e}")
    
    def extract_text_from_document(self, pdf_reader: Any) -> List[TextBlock]:
        """
        Extract text from all pages in a PDF document.
        
        Args:
            pdf_reader: PDF reader object (PyPDF2 PdfReader or pymupdf Document)
            
        Returns:
            List of TextBlock objects from all pages
        """
        all_blocks = []
        
        try:
            # Handle different types of PDF objects
            pdf_type = type(pdf_reader).__name__
            
            if pdf_type == 'PdfReader':  # PyPDF2
                pages = pdf_reader.pages
            elif pdf_type == 'Document':  # pymupdf
                # pymupdf Document can be indexed directly
                pages = [pdf_reader[i] for i in range(pdf_reader.page_count)]
            elif pdf_type == 'PDFReader':  # Our custom PDFReader class
                # Use the stored PDF document from our PDFReader
                if hasattr(pdf_reader, 'current_pdf') and pdf_reader.current_pdf:
                    stored_pdf = pdf_reader.current_pdf
                    stored_type = type(stored_pdf).__name__
                    if stored_type == 'Document':  # pymupdf
                        pages = [stored_pdf[i] for i in range(stored_pdf.page_count)]
                    elif stored_type == 'PdfReader':  # PyPDF2
                        pages = stored_pdf.pages
                    else:
                        pages = []
                else:
                    pages = []
            else:
                # Fallback: try both methods
                try:
                    pages = pdf_reader.page_count
                    pages = [pdf_reader[i] for i in range(pages)]
                except:
                    try:
                        pages = pdf_reader.pages
                    except:
                        pages = []
            
            # Check if we need to use fresh page access (for encrypted PDFs)
            use_fresh_pages = False
            if hasattr(pdf_reader, 'get_fresh_page'):
                # Test if the stored pages have content
                if pages and len(pages) > 0:
                    test_page = pages[0]
                    test_text = self._extract_text_from_page_object(test_page)
                    if not test_text or test_text.strip() == "":
                        use_fresh_pages = True
                        print(f"🔐 DEBUG: Using fresh page access for encrypted PDF")
            
            for page_num, page in enumerate(pages):
                if use_fresh_pages and hasattr(pdf_reader, 'get_fresh_page'):
                    try:
                        # Get fresh page for text extraction
                        fresh_page = pdf_reader.get_fresh_page(page_num)
                        page_blocks = self.extract_text_from_page(fresh_page, page_num)
                        # Clean up the temporary document
                        if hasattr(fresh_page, '_temp_doc'):
                            fresh_page._temp_doc.close()
                    except Exception as e:
                        print(f"🔐 DEBUG: Fresh page access failed for page {page_num}: {e}")
                        # Fallback to stored page
                        page_blocks = self.extract_text_from_page(page, page_num)
                else:
                    page_blocks = self.extract_text_from_page(page, page_num)
                
                all_blocks.extend(page_blocks)
                
        except Exception as e:
            all_blocks.append(TextBlock(
                text=f"Error processing document: {str(e)}",
                block_type="error",
                confidence=0.0,
                metadata={"error": str(e)}
            ))
        
        return all_blocks
    
    def _split_into_blocks(self, text: str) -> List[str]:
        """
        Intelligently split text into logical blocks for financial documents.
        
        This method detects content boundaries based on:
        - Document structure patterns (headers, sections, etc.)
        - Financial data patterns (account numbers, amounts, dates)
        - Content type indicators (tables, lists, paragraphs)
        - Semantic boundaries (topic changes, section breaks)
        
        Args:
            text: Raw text from PDF
            
        Returns:
            List of intelligently split text blocks
        """
        if not text:
            return []
        
        print(f"🔍 DEBUG: Splitting text of {len(text)} characters into intelligent blocks")
        
        # First, try to identify document structure patterns
        blocks = self._split_by_document_structure(text)
        
        # If we got too few blocks, try more aggressive splitting
        if len(blocks) <= 2:
            print(f"🔍 DEBUG: Only got {len(blocks)} blocks, trying aggressive splitting...")
            blocks = self._split_aggressively(text)
        
        # If still too few, try semantic splitting
        if len(blocks) <= 3:
            print(f"🔍 DEBUG: Still only {len(blocks)} blocks, trying semantic splitting...")
            blocks = self._split_semantically(text)
        
        # Clean and validate blocks
        cleaned_blocks = []
        for i, block in enumerate(blocks):
            cleaned_block = block.strip()
            if cleaned_block and len(cleaned_block) > 10:  # Minimum meaningful block size
                cleaned_blocks.append(cleaned_block)
                print(f"🔍 DEBUG: Block {i+1}: {len(cleaned_block)} chars - {cleaned_block[:50]}...")
        
        print(f"🔍 DEBUG: Final result: {len(cleaned_blocks)} intelligent text blocks")
        return cleaned_blocks
    
    def _split_by_document_structure(self, text: str) -> List[str]:
        """Split text based on document structure patterns."""
        blocks = []
        
        # Split by common financial document patterns
        # Look for headers, section breaks, and content boundaries
        
        # Pattern 1: Split by headers (text in caps, followed by content)
        header_pattern = r'([A-Z][A-Z\s\-]+:?)\s*\n'
        header_splits = re.split(header_pattern, text)
        
        if len(header_splits) > 1:
            # Reconstruct blocks with headers
            for i in range(0, len(header_splits) - 1, 2):
                if i + 1 < len(header_splits):
                    header = header_splits[i].strip()
                    content = header_splits[i + 1].strip()
                    if header and content:
                        blocks.append(f"{header}\n{content}")
                    elif content:
                        blocks.append(content)
        
        # Pattern 2: Split by section breaks (double newlines, dashes, etc.)
        if not blocks:
            section_pattern = r'\n\s*[-=*]\s*\n|\n\s*\n+'
            blocks = re.split(section_pattern, text)
        
        # Pattern 3: Split by financial data patterns
        if not blocks:
            # Look for patterns like account numbers, dates, amounts
            financial_pattern = r'(\d{10,}|[A-Z]{2,}\d{2,}|Rs\.?\s*\d+|\d{1,2}[-/]\d{1,2}[-/]\d{2,4})'
            splits = re.split(financial_pattern, text)
            if len(splits) > 1:
                # Group related content
                current_block = ""
                for split in splits:
                    if split.strip():
                        current_block += split
                        if len(current_block) > 200:  # Reasonable block size
                            blocks.append(current_block.strip())
                            current_block = ""
                if current_block.strip():
                    blocks.append(current_block.strip())
        
        return blocks
    
    def _split_aggressively(self, text: str) -> List[str]:
        """Split text more aggressively when structure-based splitting fails."""
        blocks = []
        
        # Split by single newlines and clean up
        lines = text.split('\n')
        current_block = []
        current_length = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Start new block if we hit certain patterns
            if (re.match(r'^[A-Z][A-Z\s]+:', line) or  # Header pattern
                re.match(r'^\d{10,}', line) or           # Account number
                re.match(r'^Rs\.?\s*\d+', line) or       # Amount
                re.match(r'^\d{1,2}[-/]\d{1,2}', line) or # Date
                current_length > 300):                    # Block size limit
                
                if current_block:
                    blocks.append('\n'.join(current_block))
                    current_block = []
                    current_length = 0
            
            current_block.append(line)
            current_length += len(line)
        
        # Add final block
        if current_block:
            blocks.append('\n'.join(current_block))
        
        return blocks
    
    def _split_semantically(self, text: str) -> List[str]:
        """Split text based on semantic content changes."""
        blocks = []
        
        # Split by content type changes
        # Look for transitions between different types of information
        
        # Split by sentence boundaries when content changes significantly
        sentences = re.split(r'[.!?]\s+', text)
        
        current_block = []
        current_topic = None
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Detect topic change
            topic = self._detect_sentence_topic(sentence)
            
            if current_topic and topic != current_topic and len(current_block) > 0:
                # Topic changed, save current block
                blocks.append('. '.join(current_block) + '.')
                current_block = []
                current_topic = topic
            
            current_block.append(sentence)
            current_topic = topic
            
            # Also split by block size
            if len('. '.join(current_block)) > 400:
                blocks.append('. '.join(current_block) + '.')
                current_block = []
                current_topic = None
        
        # Add final block
        if current_block:
            blocks.append('. '.join(current_block) + '.')
        
        return blocks
    
    def _detect_sentence_topic(self, sentence: str) -> str:
        """Detect the topic/type of a sentence."""
        sentence_lower = sentence.lower()
        
        if any(word in sentence_lower for word in ['account', 'number', 'holder', 'branch']):
            return 'account_info'
        elif any(word in sentence_lower for word in ['interest', 'rate', 'amount', 'balance']):
            return 'financial_data'
        elif any(word in sentence_lower for word in ['date', 'period', 'statement']):
            return 'temporal_info'
        elif any(word in sentence_lower for word in ['table', 'row', 'column', 'header']):
            return 'tabular_data'
        else:
            return 'general_info'
    
    def _classify_blocks(self, text_blocks: List[str]) -> List[TextBlock]:
        """
        Classify text blocks based on their content and structure.
        
        Args:
            text_blocks: List of text strings
            
        Returns:
            List of classified TextBlock objects
        """
        classified_blocks = []
        
        for block in text_blocks:
            block_type = self._determine_block_type(block)
            confidence = self._calculate_confidence(block, block_type)
            
            text_block = TextBlock(
                text=block,
                block_type=block_type,
                confidence=confidence,
                metadata=self._extract_metadata(block, block_type)
            )
            
            classified_blocks.append(text_block)
        
        return classified_blocks
    
    def _determine_block_type(self, text: str) -> str:
        """
        Determine the type of a text block based on its content.
        
        Args:
            text: Text content
            
        Returns:
            Block type as string
        """
        text = text.strip()
        
        # Check for headings (short text, often in caps, ends with colon)
        if len(text) < 100 and (text.isupper() or text.endswith(':')):
            return 'heading'
        
        # Check for list items (start with bullet points, numbers, or dashes)
        if re.match(r'^[\•\-\*\d]+\.?\s+', text):
            return 'list_item'
        
        # Check for table-like content (contains multiple tabs or consistent spacing)
        if '\t' in text or self._looks_like_table(text):
            return 'table'
        
        # Check for short paragraphs (likely headers or labels)
        if len(text) < 50:
            return 'short_text'
        
        # Default to paragraph
        return 'paragraph'
    
    def _looks_like_table(self, text: str) -> bool:
        """
        Check if text looks like table content for financial documents.
        
        Args:
            text: Text to analyze
            
        Returns:
            True if text appears to be table content
        """
        # Check for tab-separated content
        if '\t' in text:
            return True
        
        lines = text.split('\n')
        if len(lines) < 2:
            return False
        
        # Check for financial table patterns
        # Look for patterns like: Date | Amount | Balance | etc.
        if any(pattern in text for pattern in ['Date', 'Amount', 'Balance', 'Transaction', 'Credit', 'Debit', 'Interest', 'Principal']):
            return True
        
        # Check for number-heavy lines (typical in financial tables)
        number_lines = 0
        for line in lines[:5]:  # Check first 5 lines
            if re.search(r'\d+\.?\d*', line):  # Contains numbers
                number_lines += 1
        
        if number_lines >= 3:  # If most lines contain numbers, likely a table
            return True
        
        # Check for consistent delimiter patterns
        if any('|' in line for line in lines[:3]):
            return True
        
        # Check for currency patterns (Rs., $, etc.)
        if re.search(r'Rs\.?\s*\d+|[\$\€\£]\s*\d+', text):
            return True
        
        # Check if lines have consistent spacing patterns
        space_patterns = []
        for line in lines[:3]:  # Check first few lines
            spaces = [len(space) for space in re.findall(r'\s+', line)]
            if spaces:
                space_patterns.append(spaces)
        
        # If we have consistent spacing patterns, it might be a table
        if len(space_patterns) >= 2:
            return True
        
        return False
    
    def _calculate_confidence(self, text: str, block_type: str) -> float:
        """
        Calculate confidence score for block classification.
        
        Args:
            text: Text content
            block_type: Determined block type
            
        Returns:
            Confidence score (0.0 to 1.0)
        """
        base_confidence = 0.7
        
        # Adjust confidence based on block type and characteristics
        if block_type == 'heading':
            if text.isupper() and len(text) < 50:
                base_confidence += 0.2
            elif text.endswith(':') and len(text) < 100:
                base_confidence += 0.1
        
        elif block_type == 'list_item':
            if re.match(r'^[\•\-\*\d]+\.?\s+', text):
                base_confidence += 0.2
        
        elif block_type == 'table':
            if '\t' in text:
                base_confidence += 0.2
            elif self._looks_like_table(text):
                base_confidence += 0.1
        
        elif block_type == 'paragraph':
            if len(text) > 100:  # Long text is likely a paragraph
                base_confidence += 0.1
        
        return min(1.0, base_confidence)
    
    def _extract_metadata(self, text: str, block_type: str) -> Dict[str, Any]:
        """
        Extract metadata from text block.
        
        Args:
            text: Text content
            block_type: Block type
            
        Returns:
            Dictionary of metadata
        """
        metadata = {
            'length': len(text),
            'word_count': len(text.split()),
            'line_count': len(text.split('\n')),
            'has_numbers': bool(re.search(r'\d', text)),
            'has_special_chars': bool(re.search(r'[^\w\s]', text))
        }
        
        # Add type-specific metadata
        if block_type == 'heading':
            metadata['is_uppercase'] = text.isupper()
            metadata['ends_with_colon'] = text.endswith(':')
        
        elif block_type == 'list_item':
            metadata['list_marker'] = re.match(r'^([\•\-\*\d]+\.?)\s+', text).group(1) if re.match(r'^[\•\-\*\d]+\.?\s+', text) else None
        
        elif block_type == 'table':
            metadata['column_count'] = text.count('\t') + 1 if '\t' in text else 1
        
        return metadata
    
    def get_structured_text(self, text_blocks: List[TextBlock]) -> Dict[str, Any]:
        """
        Convert text blocks into a structured format.
        
        Args:
            text_blocks: List of TextBlock objects
            
        Returns:
            Structured dictionary representation
        """
        structured = {
            'total_blocks': len(text_blocks),
            'block_types': {},
            'content': {
                'headings': [],
                'paragraphs': [],
                'list_items': [],
                'tables': [],
                'other': []
            },
            'statistics': {
                'total_text_length': 0,
                'total_words': 0,
                'average_confidence': 0.0
            }
        }
        
        total_confidence = 0.0
        
        for block in text_blocks:
            # Count block types
            block_type = block.block_type
            if block_type not in structured['block_types']:
                structured['block_types'][block_type] = 0
            structured['block_types'][block_type] += 1
            
            # Add to appropriate content category
            if block_type == 'heading':
                structured['content']['headings'].append({
                    'text': block.text,
                    'confidence': block.confidence,
                    'metadata': block.metadata
                })
            elif block_type == 'paragraph':
                structured['content']['paragraphs'].append({
                    'text': block.text,
                    'confidence': block.confidence,
                    'metadata': block.metadata
                })
            elif block_type == 'list_item':
                structured['content']['list_items'].append({
                    'text': block.text,
                    'confidence': block.confidence,
                    'metadata': block.metadata
                })
            elif block_type == 'table':
                structured['content']['tables'].append({
                    'text': block.text,
                    'confidence': block.confidence,
                    'metadata': block.metadata
                })
            else:
                structured['content']['other'].append({
                    'text': block.text,
                    'confidence': block.confidence,
                    'metadata': block.metadata
                })
            
            # Update statistics
            structured['statistics']['total_text_length'] += len(block.text)
            structured['statistics']['total_words'] += block.metadata.get('word_count', 0)
            total_confidence += block.confidence
        
        # Calculate average confidence
        if text_blocks:
            structured['statistics']['average_confidence'] = total_confidence / len(text_blocks)
        
        return structured
