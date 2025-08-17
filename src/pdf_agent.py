"""
DataFin - Refactored Financial Statement Processing Agent

This is the main entry point that imports and uses the modular components.
"""

import os
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime
import logging

from agent_base import PDFProcessingAgent, AgentState
from workflow_handlers import WorkflowHandlers
from agent_helpers import (
    validate_file_path, 
    get_file_info, 
    create_error_response, 
    create_success_response
)

logger = logging.getLogger(__name__)


class ModularPDFProcessingAgent(PDFProcessingAgent):
    """
    Modular DataFin Financial Statement Processing Agent using clean, maintainable components.
    
    This class extends the base agent and integrates the workflow handlers
    and utilities for a professional, scalable implementation.
    """
    
    def __init__(self, 
                 openai_api_key: Optional[str] = None,
                 anthropic_api_key: Optional[str] = None,
                 model_name: str = "auto",
                 prefer_pymupdf: bool = True):
        """Initialize the refactored agent."""
        super().__init__(openai_api_key, anthropic_api_key, model_name, prefer_pymupdf)
        
        # Initialize workflow handlers
        self.workflow_handlers = WorkflowHandlers(self)
        
        # Rebuild workflow with handlers
        self.workflow = self._build_workflow_with_handlers()
    
    def _build_workflow_with_handlers(self):
        """Build the workflow using the workflow handlers."""
        from langgraph.graph import StateGraph, END
        
        # Define the workflow nodes
        workflow = StateGraph(AgentState)
        
        # Add nodes using handlers
        workflow.add_node("analyze_document", self.workflow_handlers._analyze_document)
        workflow.add_node("determine_strategy", self.workflow_handlers._determine_strategy)
        workflow.add_node("extract_data", self.workflow_handlers._extract_data_with_chunks)
        workflow.add_node("validate_and_refine", self.workflow_handlers._validate_and_refine)
        workflow.add_node("format_response", self.workflow_handlers._format_response)
        
        # Set entry point
        workflow.set_entry_point("analyze_document")
        
        # Define the flow
        workflow.add_edge("analyze_document", "determine_strategy")
        workflow.add_edge("determine_strategy", "extract_data")
        workflow.add_edge("extract_data", "validate_and_refine")
        workflow.add_edge("validate_and_refine", "format_response")
        workflow.add_edge("format_response", END)
        
        # Compile the workflow
        return workflow.compile()
    
    def process_document(self, text_content: str, file_path: str = None) -> Dict[str, Any]:
        """
        Process document text content using the AI agent.
        
        Args:
            text_content: Extracted text from the PDF
            file_path: Optional file path for context
            
        Returns:
            Processing result with extracted data
        """
        try:
            # Create initial state
            initial_state = AgentState(
                text_content=text_content,
                file_path=file_path or "",
                current_step="document_processing",
                extracted_data={},
                validation_errors=[],
                processing_logs=[]
            )
            
            # Run the workflow
            result = self.workflow.invoke(initial_state)
            
            # Extract the final result
            if hasattr(result, 'extracted_data'):
                return {
                    "success": True,
                    "data": result.extracted_data,
                    "logs": result.processing_logs,
                    "file_path": file_path
                }
            else:
                return {
                    "success": False,
                    "error": "Workflow did not return expected result structure",
                    "raw_result": result
                }
                
        except Exception as e:
            logger.error(f"Error processing document: {e}")
            return {
                "success": False,
                "error": str(e),
                "file_path": file_path
            }
    
    async def validate_and_refine(self, processing_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and refine the processing results.
        
        Args:
            processing_result: Raw processing result from the agent
            
        Returns:
            Refined and validated result
        """
        try:
            if not processing_result.get("success", False):
                return processing_result
            
            # Extract data for validation
            data = processing_result.get("data", {})
            
            # Basic validation - check for required fields
            required_fields = ["document_type", "extracted_text"]
            missing_fields = [field for field in required_fields if not data.get(field)]
            
            if missing_fields:
                return {
                    "success": False,
                    "error": f"Missing required fields: {', '.join(missing_fields)}",
                    "data": data
                }
            
            # Refine the data structure
            refined_data = {
                "document_type": data.get("document_type", "Unknown"),
                "extracted_text": data.get("extracted_text", ""),
                "tables": data.get("tables", []),
                "key_values": data.get("key_values", {}),
                "confidence_score": data.get("confidence_score", 0.8),
                "processing_timestamp": datetime.now().isoformat(),
                "validation_status": "validated"
            }
            
            # Add any additional extracted data
            for key, value in data.items():
                if key not in refined_data and value is not None:
                    refined_data[key] = value
            
            return {
                "success": True,
                "data": refined_data,
                "validation_errors": [],
                "refinement_notes": ["Data structure standardized", "Confidence scores added"]
            }
            
        except Exception as e:
            logger.error(f"Error in validation and refinement: {e}")
            return {
                "success": False,
                "error": f"Validation failed: {str(e)}",
                "raw_data": processing_result
            }
    
    def process_document_with_validation(self, file_path: str, password: str = None) -> Dict[str, Any]:
        """
        Process a document with additional validation and error handling.
        
        Args:
            file_path: Path to the PDF file
            password: Password for encrypted PDFs
            
        Returns:
            Processing result with enhanced error handling
        """
        # Validate file path
        if not validate_file_path(file_path):
            return create_error_response(
                "Invalid file path",
                "File validation failed",
                {"file_path": file_path}
            )
        
        # Get file information
        file_info = get_file_info(file_path)
        
        try:
            # Process the document
            result = self.process_document(file_path, password)
            
            # Add file information to metadata
            if isinstance(result, dict) and 'metadata' in result:
                result['metadata']['file_info'] = file_info
            
            return result
            
        except Exception as e:
            return create_error_response(
                "Processing failed",
                str(e),
                {"file_path": file_path, "file_info": file_info}
            )
    
    async def extract_client_information(self, text_content: str) -> Optional[Dict[str, Any]]:
        """
        Extract client information from document text content.
        
        Args:
            text_content: Extracted text from the PDF document
            
        Returns:
            Dictionary containing client information (name, gstin, pan, address)
        """
        try:
            # Use LLM to extract client information
            prompt = f"""
            Extract client information from the following document text. 
            Look for company name, GSTIN, PAN, and address information.
            
            Document text:
            {text_content[:2000]}  # Limit text length for LLM processing
            
            Return a JSON object with the following structure:
            {{
                "name": "Company/Client Name",
                "gstin": "GSTIN number if found",
                "pan": "PAN number if found", 
                "address": "Company address if found"
            }}
            
            If any field is not found, use an empty string.
            """
            
            # Use the LLM to extract information
            response = await self._call_llm(prompt)
            
            if response and isinstance(response, str):
                # Try to parse JSON response
                try:
                    import json
                    client_info = json.loads(response)
                    
                    # Validate required fields
                    required_fields = ['name', 'gstin', 'pan', 'address']
                    for field in required_fields:
                        if field not in client_info:
                            client_info[field] = ''
                    
                    return client_info
                    
                except json.JSONDecodeError:
                    # Fallback to basic extraction
                    return self._extract_basic_client_info(text_content)
            
            # Fallback to basic extraction
            return self._extract_basic_client_info(text_content)
            
        except Exception as e:
            print(f"Error extracting client information: {e}")
            # Fallback to basic extraction
            return self._extract_basic_client_info(text_content)
    
    def _extract_basic_client_info(self, text_content: str) -> Dict[str, str]:
        """Basic client information extraction using pattern matching."""
        import re
        
        # Extract GSTIN pattern
        gstin_pattern = r'[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}'
        gstin_match = re.search(gstin_pattern, text_content.upper())
        gstin = gstin_match.group(0) if gstin_match else ""
        
        # Extract PAN pattern
        pan_pattern = r'[A-Z]{5}[0-9]{4}[A-Z]{1}'
        pan_match = re.search(pan_pattern, text_content.upper())
        pan = pan_match.group(0) if pan_match else ""
        
        # Basic name extraction (first line that looks like a company name)
        lines = text_content.split('\n')
        name = ""
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            if line and len(line) > 3 and len(line) < 100:
                # Skip lines that are likely not company names
                if not re.match(r'^[0-9\s\-\.]+$', line):  # Not just numbers/dates
                    name = line
                    break
        
        return {
            "name": name,
            "gstin": gstin,
            "pan": pan,
            "address": ""
        }
    
    async def _call_llm(self, prompt: str) -> Optional[str]:
        """Call the LLM with a prompt."""
        try:
            # This is a placeholder - in a real implementation, you would call your LLM
            # For now, return None to trigger fallback
            return None
        except Exception as e:
            print(f"Error calling LLM: {e}")
            return None
    
    def get_processing_status(self, file_path: str) -> Dict[str, Any]:
        """
        Get the processing status and information for a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Status information
        """
        try:
            file_info = get_file_info(file_path)
            
            # Check if file is being processed or has been processed
            # This is a simplified implementation
            status = {
                'file_path': file_path,
                'file_info': file_info,
                'status': 'unknown',
                'last_processed': None,
                'processing_history': []
            }
            
            return create_success_response(status, {"operation": "status_check"})
            
        except Exception as e:
            return create_error_response(
                f"Status check failed: {str(e)}",
                "Status check error",
                {"file_path": file_path}
            )
    
    def batch_process_documents(self, file_paths: List[str], passwords: Dict[str, str] = None) -> Dict[str, Any]:
        """
        Process multiple documents in batch.
        
        Args:
            file_paths: List of file paths to process
            passwords: Dictionary mapping file paths to passwords
            
        Returns:
            Batch processing results
        """
        if passwords is None:
            passwords = {}
        
        results = []
        errors = []
        
        for file_path in file_paths:
            try:
                password = passwords.get(file_path)
                result = self.process_document_with_validation(file_path, password)
                
                if result.get('success', False):
                    results.append({
                        'file_path': file_path,
                        'status': 'success',
                        'result': result
                    })
                else:
                    errors.append({
                        'file_path': file_path,
                        'status': 'failed',
                        'error': result.get('error', 'Unknown error')
                    })
                    
            except Exception as e:
                errors.append({
                    'file_path': file_path,
                    'status': 'error',
                    'error': str(e)
                })
        
        # Create batch result
        batch_result = {
            'total_files': len(file_paths),
            'successful': len(results),
            'failed': len(errors),
            'results': results,
            'errors': errors
        }
        
        return create_success_response(
            batch_result, 
            {"operation": "batch_processing"}
        )


# Backward compatibility - export the main class
PDFProcessingAgent = ModularPDFProcessingAgent


def main():
    """Example usage of the refactored DataFin financial statement processing agent."""
    import os
    from dotenv import load_dotenv
    
    # Load environment variables
    load_dotenv()
    
    # Initialize the agent
    agent = ModularPDFProcessingAgent(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        model_name="auto"
    )
    
    print(f"Using LLM provider: {agent.llm_provider}")
    print(f"Model: {agent.llm.model_name}")
    
    # Example file path
    from config.settings import SAMPLE_PDF_PATH, SAMPLE_PDF_PASSWORD
    file_path = SAMPLE_PDF_PATH
    
    if os.path.exists(file_path):
        print(f"Processing document: {file_path}")
        
        # Process the document
        result = agent.process_document_with_validation(file_path, password=SAMPLE_PDF_PASSWORD)
        
        # Display results
        print("\n" + "="*50)
        print("PROCESSING RESULTS")
        print("="*50)
        print(f"Success: {result.get('success', False)}")
        
        if result.get('success', False):
            print("\nExtracted Data:")
            print(json.dumps(result.get('extracted_data', {}), indent=2))
        else:
            print(f"\nError: {result.get('error', 'Unknown error')}")
            print(f"Context: {result.get('context', 'No context')}")
    else:
        print(f"File not found: {file_path}")


if __name__ == "__main__":
    main()
