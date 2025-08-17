"""
PDF Reader Module - Handles password-protected PDFs and basic operations
"""

import os
from typing import Any, Optional, Dict
import PyPDF2
from PyPDF2 import PdfReader

# Import pymupdf if available
try:
    import fitz
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

class PDFReader:
    """
    A class to handle PDF file operations including opening, reading metadata,
    and handling password-protected files.
    """
    
    def __init__(self, prefer_pymupdf: bool = True):
        """
        Initialize the PDF reader.
        
        Args:
            prefer_pymupdf: Whether to prefer pymupdf over PyPDF2 (now enabled by default)
        """
        self.prefer_pymupdf = prefer_pymupdf and PYMUPDF_AVAILABLE
        self.current_pdf = None
        
    def open_pdf(self, file_path: str, password: Optional[str] = None) -> Any:
        """
        Open a PDF file using the preferred method.
        
        Args:
            file_path: Path to the PDF file
            password: Password if the PDF is encrypted
            
        Returns:
            PDF document object (pymupdf Document or PyPDF2 PdfReader)
        """
        print(f"🔐 DEBUG: PDFReader.open_pdf called with file: {file_path}, password: {password}")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found: {file_path}")
            
        if not file_path.lower().endswith('.pdf'):
            raise ValueError(f"File is not a PDF: {file_path}")
            
        try:
            if self.prefer_pymupdf and PYMUPDF_AVAILABLE:
                print(f"🔐 DEBUG: Using pymupdf to open PDF")
                return self._open_with_pymupdf(file_path, password)
            else:
                print(f"🔐 DEBUG: Using PyPDF2 to open PDF")
                return self._open_with_pymupdf(file_path, password)
        except Exception as e:
            print(f"🔐 DEBUG: Preferred method failed: {e}")
            # Fallback to other method if preferred method fails
            if self.prefer_pymupdf and PYMUPDF_AVAILABLE:
                try:
                    print(f"🔐 DEBUG: Falling back to PyPDF2")
                    return self._open_with_pypdf2(file_path, password)
                except Exception as e2:
                    print(f"🔐 DEBUG: Both methods failed. Pymupdf: {e}, PyPDF2: {e2}")
                    raise Exception(f"Failed to open PDF with both methods. "
                                 f"Pymupdf error: {e}, PyPDF2 error: {e2}")
            else:
                try:
                    print(f"🔐 DEBUG: Falling back to pymupdf")
                    return self._open_with_pymupdf(file_path, password)
                except Exception as e2:
                    print(f"🔐 DEBUG: Both methods failed. PyPDF2: {e}, Pymupdf: {e2}")
                    raise Exception(f"Failed to open PDF with both methods. "
                                 f"PyPDF2 error: {e}, Pymupdf error: {e2}")
    
    def _open_with_pymupdf(self, file_path: str, password: Optional[str] = None) -> Any:
        """
        Open PDF using pymupdf (fitz).
        
        Args:
            file_path: Path to the PDF file
            password: Password if the PDF is encrypted
            
        Returns:
            pymupdf document object
        """
        print(f"🔐 DEBUG: _open_with_pymupdf called with file: {file_path}, password: {password}")
        
        try:
            # Open the PDF first
            print(f"🔐 DEBUG: Opening PDF with fitz.open")
            pdf_doc = fitz.open(file_path)
            print(f"🔐 DEBUG: PDF opened with fitz. Document type: {type(pdf_doc).__name__}")
            
            # Check if document needs password
            needs_pass = pdf_doc.needs_pass
            print(f"🔐 DEBUG: PDF needs password: {needs_pass}")
            
            # If password provided and document needs it, authenticate
            if password and needs_pass:
                print(f"🔐 DEBUG: Attempting to authenticate with password: {password}")
                auth_result = pdf_doc.authenticate(password)
                print(f"🔐 DEBUG: Authentication result: {auth_result}")
                
                if auth_result == 0:
                    print(f"🔐 DEBUG: Authentication failed - closing document")
                    pdf_doc.close()
                    raise Exception(f"Invalid password for PDF: {file_path}")
                else:
                    print(f"🔐 DEBUG: Authentication successful (result: {auth_result})")
                    # After authentication, check if PDF is still encrypted
                    needs_pass_after = pdf_doc.needs_pass
                    print(f"🔐 DEBUG: PDF needs password after auth: {needs_pass_after}")
            elif needs_pass and not password:
                print(f"🔐 DEBUG: PDF needs password but none provided")
                pdf_doc.close()
                raise Exception(f"PDF is encrypted but no password provided: {file_path}")
            else:
                print(f"🔐 DEBUG: No password needed or password not required")
            
            # Verify document is accessible
            try:
                page_count = pdf_doc.page_count
                print(f"🔐 DEBUG: Document accessible. Page count: {page_count}")
                
                # Test if we can actually extract text after authentication
                if page_count > 0:
                    test_page = pdf_doc[0]
                    test_text = test_page.get_text()
                    if test_text and test_text.strip():
                        print(f"🔐 DEBUG: Text extraction verified - got {len(test_text)} chars")
                    else:
                        print(f"🔐 DEBUG: Warning - text extraction returned empty content")
                        
            except Exception as e:
                print(f"🔐 DEBUG: Document not accessible after opening: {e}")
                pdf_doc.close()
                raise Exception(f"PDF document not accessible: {e}")
            
            # Store the authenticated document and file info for fresh access
            self.current_pdf = pdf_doc
            self._file_path = file_path
            self._password = password
            print(f"🔐 DEBUG: PDF successfully opened and stored in current_pdf")
            return pdf_doc
            
        except fitz.FileDataError as e:
            print(f"🔐 DEBUG: FileDataError: {e}")
            if "password" in str(e).lower():
                raise Exception(f"Invalid password for PDF: {file_path}")
            else:
                raise Exception(f"Failed to open PDF with pymupdf: {e}")
        except Exception as e:
            print(f"🔐 DEBUG: Exception in _open_with_pymupdf: {e}")
            raise Exception(f"Failed to open PDF with pymupdf: {e}")
    
    def _open_with_pypdf2(self, file_path: str, password: Optional[str] = None) -> Any:
        """
        Open PDF using PyPDF2.
        
        Args:
            file_path: Path to the PDF file
            password: Password if the PDF is encrypted
            
        Returns:
            PyPDF2 PdfReader object
        """
        print(f"🔐 DEBUG: _open_with_pypdf2 called with file: {file_path}, password: {password}")
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PdfReader(file)
                
                if pdf_reader.is_encrypted:
                    print(f"🔐 DEBUG: PDF is encrypted, attempting to decrypt with password")
                    if password:
                        pdf_reader.decrypt(password)
                        print(f"🔐 DEBUG: PDF decrypted successfully")
                    else:
                        raise ValueError("PDF is encrypted but no password provided")
                
                return pdf_reader
                
        except Exception as e:
            print(f"🔐 DEBUG: Failed to open PDF with PyPDF2: {e}")
            raise
    
    def extract_text(self, file_path: str, password: Optional[str] = None) -> Optional[str]:
        """
        Extract text content from a PDF file.
        
        Args:
            file_path: Path to the PDF file
            password: Password if the PDF is encrypted
            
        Returns:
            Extracted text content as string, or None if extraction fails
        """
        try:
            # Open the PDF
            pdf_doc = self.open_pdf(file_path, password)
            
            text_content = ""
            
            if self.prefer_pymupdf and PYMUPDF_AVAILABLE:
                # Extract text using pymupdf
                for page_num in range(len(pdf_doc)):
                    page = pdf_doc[page_num]
                    text_content += page.get_text()
            else:
                # Extract text using PyPDF2
                for page in pdf_doc.pages:
                    text_content += page.extract_text()
            
            return text_content.strip()
            
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return None
    
    def get_metadata(self) -> Dict[str, Any]:
        """
        Get PDF metadata.
        
        Returns:
            Dictionary containing PDF metadata
        """
        if self.current_pdf is None:
            raise Exception("No PDF is currently open")
            
        try:
            # Check the actual type to determine the library
            pdf_type = type(self.current_pdf).__name__
            
            if pdf_type == 'Document':  # pymupdf
                metadata = self.current_pdf.metadata
                return {
                    'title': metadata.get('title', ''),
                    'author': metadata.get('author', ''),
                    'subject': metadata.get('subject', ''),
                    'creator': metadata.get('creator', ''),
                    'producer': metadata.get('producer', ''),
                    'creation_date': metadata.get('creationDate', ''),
                    'modification_date': metadata.get('modDate', '')
                }
            elif pdf_type == 'PdfReader':  # PyPDF2
                metadata = self.current_pdf.metadata
                return {
                    'title': metadata.get('/Title', ''),
                    'author': metadata.get('/Author', ''),
                    'subject': metadata.get('/Subject', ''),
                    'creator': metadata.get('/Creator', ''),
                    'producer': metadata.get('/Producer', ''),
                    'creation_date': metadata.get('/CreationDate', ''),
                    'modification_date': metadata.get('/ModDate', '')
                }
            else:
                # Fallback: try both methods
                try:
                    metadata = self.current_pdf.metadata
                    return {
                        'title': metadata.get('title', ''),
                        'author': metadata.get('author', ''),
                        'subject': metadata.get('subject', ''),
                        'creator': metadata.get('creator', ''),
                        'producer': metadata.get('producer', ''),
                        'creation_date': metadata.get('creationDate', ''),
                        'modification_date': metadata.get('modDate', '')
                    }
                except:
                    metadata = self.current_pdf.metadata
                    return {
                        'title': metadata.get('/Title', ''),
                        'author': metadata.get('/Author', ''),
                        'subject': metadata.get('/Subject', ''),
                        'creator': metadata.get('/Creator', ''),
                        'producer': metadata.get('/Creator', ''),
                        'creation_date': metadata.get('/CreationDate', ''),
                        'modification_date': metadata.get('/ModDate', '')
                    }
        except Exception as e:
            return {'error': f"Failed to extract metadata: {e}"}
    
    def get_page_count(self) -> int:
        """
        Get the number of pages in the PDF.
        
        Returns:
            Number of pages
        """
        if self.current_pdf is None:
            raise Exception("No PDF is currently open")
            
        try:
            # Check the actual type to determine the library
            pdf_type = type(self.current_pdf).__name__
            
            if pdf_type == 'Document':  # pymupdf
                # pymupdf document - use page_count property
                return self.current_pdf.page_count
            elif pdf_type == 'PdfReader':  # PyPDF2
                # PyPDF2 document - use pages attribute
                return len(self.current_pdf.pages)
            else:
                # Fallback: try both methods
                try:
                    return self.current_pdf.page_count
                except:
                    try:
                        return len(self.current_pdf.pages)
                    except:
                        return len(self.current_pdf)
                    
        except Exception as e:
            raise Exception(f"Failed to get page count: {e}")
    
    def is_encrypted(self) -> bool:
        """
        Check if the PDF is encrypted.
        
        Returns:
            True if encrypted, False otherwise
        """
        if self.current_pdf is None:
            raise Exception("No PDF is currently open")
            
        try:
            # Try pymupdf first (preferred)
            if hasattr(self.current_pdf, 'metadata') and not hasattr(self.current_pdf, 'pages'):
                return self.current_pdf.needs_pass
            else:  # PyPDF2 fallback
                return self.current_pdf.is_encrypted
        except Exception as e:
            raise Exception(f"Failed to check encryption status: {e}")
    
    def get_fresh_page(self, page_num: int) -> Any:
        """
        Get a fresh page object by reopening the PDF.
        This is needed because some encrypted PDFs require fresh authentication
        for text extraction to work properly.
        """
        if not hasattr(self, '_file_path') or not hasattr(self, '_password'):
            raise Exception("PDF file path or password not available for fresh page access")
        
        try:
            # Open PDF fresh for this page access
            fresh_doc = fitz.open(self._file_path)
            if self._password:
                auth_result = fresh_doc.authenticate(self._password)
                if auth_result == 0:
                    fresh_doc.close()
                    raise Exception("Failed to authenticate fresh PDF")
            
            # Get the requested page
            if page_num < fresh_doc.page_count:
                page = fresh_doc[page_num]
                # Store the document temporarily so it doesn't get garbage collected
                page._temp_doc = fresh_doc
                return page
            else:
                fresh_doc.close()
                raise Exception(f"Page {page_num} does not exist")
                
        except Exception as e:
            raise Exception(f"Failed to get fresh page {page_num}: {e}")
    
    def close(self):
        """Close the current PDF."""
        if hasattr(self.current_pdf, 'close'):  # pymupdf
            self.current_pdf.close()
        self.current_pdf = None
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
