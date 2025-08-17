"""
DataFin - Core Financial Statement Processing Agent

This module contains the main PDFProcessingAgent class and core initialization logic.
"""

import os
from typing import Dict, Any, List, Optional, TypedDict
from pathlib import Path

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END

from pdf_extractor.pdf_reader import PDFReader
from pdf_extractor.text_extractor import TextExtractor
from pdf_extractor.table_extractor import TableExtractor
from llm_processor.llm_client import LLMClient
from llm_processor.prompt_engineer import PromptEngineer
from llm_processor.response_parser import ResponseParser
from llm_processor.data_validator import DataValidator

# Import configuration
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config.settings import (
    OPENAI_API_KEY, OPENAI_MODEL, LLM_TEMPERATURE, 
    MAX_TOKENS_PER_REQUEST, DEFAULT_MAX_TOKENS,
    ANTHROPIC_API_KEY, ANTHROPIC_MODEL
)


class AgentState(TypedDict):
    """State maintained throughout the agent's execution."""
    file_path: str
    password: Optional[str]
    document_analysis: Optional[Dict[str, Any]]
    extraction_strategy: Optional[Dict[str, Any]]
    extracted_data: Optional[Dict[str, Any]]
    validation_results: Optional[Dict[str, Any]]
    final_response: Optional[Dict[str, Any]]
    text_blocks: Optional[List]
    table_data: Optional[List]
    chunks: Optional[List]
    errors: List[str]
    current_step: str


class PDFProcessingAgent:
    """
    LangGraph-based agent for intelligent PDF processing.
    
    This agent coordinates the entire workflow:
    1. Document analysis and structure understanding
    2. Strategy determination for data extraction
    3. Intelligent data extraction from various content types
    4. Validation and refinement
    5. Structured output generation
    """
    
    def __init__(self, 
                 openai_api_key: Optional[str] = None,
                 anthropic_api_key: Optional[str] = None,
                 model_name: str = "auto",
                 prefer_pymupdf: bool = True):
        """
        Initialize the DataFin financial statement processing agent.
        
        Args:
            openai_api_key: OpenAI API key (will use env var if not provided)
            anthropic_api_key: Anthropic API key (will use env var if not provided)
            model_name: Model to use ("auto", "openai", "anthropic", or specific model name)
            prefer_pymupdf: Whether to prefer pymupdf over PyPDF2
        """
        # Initialize LLM based on configuration
        if model_name == "auto":
            # Use the same logic as taxbuddy - prefer OpenAI if available
            if openai_api_key or OPENAI_API_KEY:
                self.llm = ChatOpenAI(
                    model=OPENAI_MODEL,
                    api_key=openai_api_key or OPENAI_API_KEY,
                    temperature=LLM_TEMPERATURE,
                    max_tokens=MAX_TOKENS_PER_REQUEST
                )
                self.llm_provider = "openai"
            elif anthropic_api_key or ANTHROPIC_API_KEY:
                # Use LangChain's Anthropic integration
                from langchain_anthropic import ChatAnthropic
                self.llm = ChatAnthropic(
                    model=ANTHROPIC_MODEL,
                    api_key=anthropic_api_key or ANTHROPIC_API_KEY,
                    temperature=LLM_TEMPERATURE,
                    max_tokens=MAX_TOKENS_PER_REQUEST
                )
                self.llm_provider = "anthropic"
            else:
                raise ValueError("No API keys provided. Set OPENAI_API_KEY or ANTHROPIC_API_KEY environment variables.")
        elif model_name == "openai":
            self.llm = ChatOpenAI(
                model=OPENAI_MODEL,
                api_key=openai_api_key or OPENAI_API_KEY,
                temperature=LLM_TEMPERATURE,
                max_tokens=MAX_TOKENS_PER_REQUEST
            )
            self.llm_provider = "openai"
        elif model_name == "anthropic":
            from langchain_anthropic import ChatAnthropic
            self.llm = ChatAnthropic(
                model=ANTHROPIC_MODEL,
                api_key=anthropic_api_key or ANTHROPIC_API_KEY,
                temperature=LLM_TEMPERATURE,
                max_tokens=MAX_TOKENS_PER_REQUEST
            )
            self.llm_provider = "anthropic"
        else:
            # Specific model name provided
            if "gpt" in model_name.lower():
                self.llm = ChatOpenAI(
                    model=model_name,
                    api_key=openai_api_key or OPENAI_API_KEY,
                    temperature=LLM_TEMPERATURE,
                    max_tokens=MAX_TOKENS_PER_REQUEST
                )
                self.llm_provider = "openai"
            elif "claude" in model_name.lower():
                from langchain_anthropic import ChatAnthropic
                self.llm = ChatAnthropic(
                    model=model_name,
                    api_key=anthropic_api_key or ANTHROPIC_API_KEY,
                    temperature=LLM_TEMPERATURE,
                    max_tokens=MAX_TOKENS_PER_REQUEST
                )
                self.llm_provider = "anthropic"
            else:
                raise ValueError(f"Unknown model: {model_name}")
        
        # Initialize PDF processing tools
        self.pdf_reader = PDFReader(prefer_pymupdf=prefer_pymupdf)
        self.text_extractor = TextExtractor()
        self.table_extractor = TableExtractor()
        
        # Initialize LLM processing tools with the same configuration
        self.llm_client = LLMClient(
            api_key=openai_api_key or OPENAI_API_KEY,
            provider=self.llm_provider,
            model=model_name
        )
        self.prompt_engineer = PromptEngineer()
        self.response_parser = ResponseParser()
        self.data_validator = DataValidator()
        
        # Build the workflow graph - will be set up by subclasses
        self.workflow = None
    
    def run(self, file_path: str, password: str = None) -> Dict[str, Any]:
        """
        Run the complete PDF processing workflow.
        
        Args:
            file_path: Path to the PDF file
            password: Password for encrypted PDFs
            
        Returns:
            Dictionary containing the processing result
        """
        if not self.workflow:
            raise RuntimeError("Workflow not initialized. Use a subclass that implements the workflow.")
        
        print(f"🔐 DEBUG: agent.run() called with file: {file_path}, password: {password}")
        
        try:
            # Initialize the workflow state with correct AgentState structure
            initial_state: AgentState = {
                "file_path": file_path,
                "password": password,
                "current_step": "starting",
                "errors": [],
                "document_analysis": None,
                "extracted_data": None,
                "validation_results": None,
                "final_response": None,
                "text_blocks": [],
                "table_data": [],
                "chunks": []
            }
            
            print(f"🔐 DEBUG: Initial state created with keys: {list(initial_state.keys())}")
            
            # Execute the workflow
            result = self.workflow.invoke(initial_state)
            
            print(f"🔐 DEBUG: Workflow completed. Result keys: {list(result.keys())}")
            print(f"🔐 DEBUG: Final state - text_blocks: {len(result.get('text_blocks', []))}")
            print(f"🔐 DEBUG: Final state - chunks: {len(result.get('chunks', []))}")
            print(f"🔐 DEBUG: Final state - current_step: {result.get('current_step', 'unknown')}")
            print(f"🔐 DEBUG: Final state - errors: {len(result.get('errors', []))}")
            
            return result
            
        except Exception as e:
            print(f"❌ Error in agent workflow: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                "file_path": file_path,
                "password": password,
                "document_analysis": None,
                "extraction_strategy": None,
                "extracted_data": None,
                "validation_results": None,
                "final_response": {
                    "extracted_data": {},
                    "metadata": {
                        "file_path": file_path,
                        "processing_steps": "error",
                        "errors": [f"Workflow execution failed: {str(e)}"]
                    },
                    "success": False
                },
                "text_blocks": [],
                "table_data": [],
                "chunks": [],
                "errors": [f"Workflow execution failed: {str(e)}"],
                "current_step": "error"
            }
    
    def process_document(self, file_path: str, password: str = None) -> Dict[str, Any]:
        """
        Process a PDF document and return structured data.
        
        Args:
            file_path: Path to the PDF file
            password: Password for encrypted PDFs (if applicable)
            
        Returns:
            Dictionary containing the extracted data and processing metadata
        """
        if not self.workflow:
            raise RuntimeError("Workflow not initialized. Use a subclass that implements the workflow.")
        
        # Initialize state
        initial_state = AgentState(
            file_path=file_path,
            password=password,
            document_analysis=None,
            extraction_strategy=None,
            extracted_data=None,
            validation_results=None,
            final_response=None,
            errors=[],
            current_step="started"
        )
        
        # Execute the workflow
        try:
            print(f"🔍 DEBUG: Starting workflow execution...")
            print(f"🔍 DEBUG: Initial state keys: {list(initial_state.keys())}")
            
            result = self.workflow.invoke(initial_state)
            print(f"🔍 DEBUG: Workflow completed successfully")
            print(f"🔍 DEBUG: Result keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
            print(f"🔍 DEBUG: Final step: {result.get('current_step', 'unknown')}")
            print(f"🔍 DEBUG: Text blocks count: {len(result.get('text_blocks', []))}")
            print(f"🔍 DEBUG: Table data count: {len(result.get('table_data', []))}")
            
            return result["final_response"]
        except Exception as e:
            print(f"🔍 DEBUG: Workflow execution failed: {e}")
            import traceback
            traceback.print_exc()
            return {
                "extracted_data": {},
                "metadata": {
                    "file_path": file_path,
                    "processing_steps": "error",
                    "errors": [f"Workflow execution failed: {str(e)}"]
                },
                "success": False
            }
        finally:
            # Clean up PDF reader
            if hasattr(self.pdf_reader, 'current_pdf') and self.pdf_reader.current_pdf:
                self.pdf_reader.close()
