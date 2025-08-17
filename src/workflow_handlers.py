"""
PDF Agent Workflow Handlers

This module contains all the workflow node methods for the DataFin financial statement processing agent.
"""

import os
import json
from typing import Dict, Any, List, Optional
from pathlib import Path

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from agent_base import AgentState


class WorkflowHandlers:
    """Workflow handlers for the DataFin financial statement processing agent."""
    
    def __init__(self, agent):
        """Initialize with reference to the main agent."""
        self.agent = agent
    
    def _analyze_document(self, state: AgentState) -> AgentState:
        """
        Analyze the document structure and content.
        
        This node:
        1. Opens and reads the PDF
        2. Extracts text blocks and table data
        3. Analyzes document structure
        4. Determines content types and complexity
        """
        print(f"🔍 Analyzing document: {state['file_path']}")
        
        try:
            # Open the PDF
            pdf_doc = self.agent.pdf_reader.open_pdf(
                state['file_path'], 
                password=state.get('password')
            )
            
            if not pdf_doc:
                error_msg = f"Failed to open PDF: {state['file_path']}"
                print(f"❌ {error_msg}")
                state['errors'].append(error_msg)
                state['current_step'] = 'error'
                return state
            
            # Extract text blocks
            text_blocks = self.agent.text_extractor.extract_text_from_all_pages(pdf_doc)
            print(f"📝 Extracted {len(text_blocks)} text blocks")
            
            # Debug: Log the actual content of text blocks
            for i, block in enumerate(text_blocks):
                print(f"🔍 DEBUG: Text block {i+1}: type={type(block)}, content={str(block)[:100]}...")
                if hasattr(block, 'text'):
                    print(f"   - Has 'text' attribute: {block.text[:100]}...")
                elif isinstance(block, dict):
                    print(f"   - Is dictionary with keys: {list(block.keys())}")
                else:
                    print(f"   - Is {type(block)}: {str(block)[:100]}...")
            
            # Extract table data
            table_data = self.agent.table_extractor.extract_tables_from_all_pages(pdf_doc)
            print(f"📊 Extracted {len(table_data)} table data entries")
            
            # Debug: Log the actual content of table data
            for i, table in enumerate(table_data):
                print(f"🔍 DEBUG: Table {i+1}: type={type(table)}, content={str(table)[:100]}...")
            
            # Analyze document structure
            document_analysis = self._analyze_document_structure(text_blocks, table_data)
            
            # Update state
            state.update({
                'text_blocks': text_blocks,
                'table_data': table_data,
                'document_analysis': document_analysis,
                'current_step': 'document_analyzed'
            })
            
            print(f"✅ Document analysis completed")
            return state
            
        except Exception as e:
            error_msg = f"Error analyzing document: {str(e)}"
            print(f"❌ {error_msg}")
            state['errors'].append(error_msg)
            state['current_step'] = 'error'
            return state
    
    def _analyze_document_structure(self, text_blocks: List, table_data: List) -> Dict[str, Any]:
        """
        Analyze the structure and content of the document.
        
        Args:
            text_blocks: List of extracted text blocks
            table_data: List of extracted table data
            
        Returns:
            Dictionary containing document analysis
        """
        # Calculate average block length safely
        total_length = 0
        for block in text_blocks:
            if hasattr(block, 'text'):
                total_length += len(block.text)
            elif isinstance(block, dict):
                total_length += len(block.get('text', ''))
            else:
                total_length += len(str(block))
        
        avg_block_length = total_length / max(len(text_blocks), 1)
        
        analysis = {
            'total_pages': len(text_blocks),
            'text_content': {
                'total_blocks': len(text_blocks),
                'avg_block_length': avg_block_length,
                'content_types': self._identify_content_types(text_blocks)
            },
            'table_content': {
                'total_tables': len(table_data),
                'table_types': self._identify_table_types(table_data)
            },
            'complexity': self._assess_complexity(text_blocks, table_data)
        }
        
        return analysis
    
    def _identify_content_types(self, text_blocks: List) -> Dict[str, int]:
        """Identify types of content in text blocks."""
        content_types = {}
        
        for block in text_blocks:
            # Handle both TextBlock objects and dictionaries
            if hasattr(block, 'text'):
                text = block.text.lower()
            elif isinstance(block, dict):
                text = block.get('text', '').lower()
            else:
                text = str(block).lower()
            
            # Identify content types based on keywords
            if any(word in text for word in ['account', 'balance', 'transaction', 'statement']):
                content_types['financial'] = content_types.get('financial', 0) + 1
            elif any(word in text for word in ['invoice', 'bill', 'payment', 'amount']):
                content_types['billing'] = content_types.get('billing', 0) + 1
            elif any(word in text for word in ['form', 'application', 'certificate']):
                content_types['form'] = content_types.get('form', 0) + 1
            else:
                content_types['general'] = content_types.get('general', 0) + 1
        
        return content_types
    
    def _identify_table_types(self, table_data: List) -> Dict[str, int]:
        """Identify types of tables."""
        table_types = {}
        
        for table in table_data:
            # Analyze table structure to determine type
            table_str = str(table).lower()
            if 'account' in table_str or 'balance' in table_str:
                table_types['financial'] = table_types.get('financial', 0) + 1
            elif 'date' in table_str and 'amount' in table_str:
                table_types['transaction'] = table_types.get('transaction', 0) + 1
            else:
                table_types['general'] = table_types.get('general', 0) + 1
        
        return table_types
    
    def _assess_complexity(self, text_blocks: List, table_data: List) -> str:
        """Assess the complexity of the document."""
        total_content = len(text_blocks) + len(table_data)
        
        if total_content > 50:
            return 'high'
        elif total_content > 20:
            return 'medium'
        else:
            return 'low'
    
    def _determine_strategy(self, state: AgentState) -> AgentState:
        """
        Determine the best strategy for data extraction.
        
        This node:
        1. Analyzes the document structure
        2. Determines optimal chunking strategy
        3. Plans extraction approach
        4. Sets processing parameters
        """
        print(f"🎯 Determining extraction strategy...")
        
        try:
            analysis = state.get('document_analysis', {})
            
            # Determine chunking strategy based on document complexity
            complexity = analysis.get('complexity', 'medium')
            
            if complexity == 'high':
                chunk_size = 800
                max_chunks = 15
            elif complexity == 'medium':
                chunk_size = 1000
                max_chunks = 10
            else:
                chunk_size = 1200
                max_chunks = 8
            
            # Determine extraction approach
            if analysis.get('table_content', {}).get('total_tables', 0) > 0:
                extraction_approach = 'hybrid'  # Both text and table extraction
            else:
                extraction_approach = 'text_only'
            
            # Create extraction strategy
            strategy = {
                'chunk_size': chunk_size,
                'max_chunks': max_chunks,
                'extraction_approach': extraction_approach,
                'llm_model': self.agent.llm.model_name,
                'temperature': getattr(self.agent.llm, 'temperature', 0.3),
                'max_tokens': getattr(self.agent.llm, 'max_tokens', 4000)
            }
            
            # Update state
            state.update({
                'extraction_strategy': strategy,
                'current_step': 'strategy_determined'
            })
            
            print(f"✅ Extraction strategy determined: {extraction_approach} approach, {chunk_size} chunk size")
            return state
            
        except Exception as e:
            error_msg = f"Error determining strategy: {str(e)}"
            print(f"❌ {error_msg}")
            state['errors'].append(error_msg)
            state['current_step'] = 'error'
            return state
    
    def _extract_data_with_chunks(self, state: AgentState) -> AgentState:
        """
        Extract data using intelligent chunking.
        
        This node:
        1. Creates intelligent chunks from text and table data
        2. Processes each chunk with LLM
        3. Combines results into comprehensive extraction
        """
        print(f"🔍 Extracting data with intelligent chunking...")
        
        try:
            text_blocks = state.get('text_blocks', [])
            table_data = state.get('table_data', [])
            strategy = state.get('extraction_strategy', {})
            
            # Create intelligent chunks
            chunks = self._create_intelligent_chunks(text_blocks, table_data, strategy)
            print(f"📦 Created {len(chunks)} intelligent chunks")
            
            # Process each chunk
            chunk_results = []
            for i, chunk in enumerate(chunks):
                print(f"🔄 Processing chunk {i+1}/{len(chunks)}...")
                print(f"🔍 DEBUG: Chunk {i+1} type: {type(chunk)}")
                print(f"🔍 DEBUG: Chunk {i+1} content: {chunk}")
                
                try:
                    # Create prompt for this chunk
                    # The prompt engineer expects TextBlock objects, so we need to create a mock TextBlock
                    # from the chunk content, or modify the call to pass the content directly
                    
                    # Option 1: Create a mock TextBlock object
                    class MockTextBlock:
                        def __init__(self, text, block_type="text", confidence=0.9):
                            self.text = text
                            self.block_type = block_type
                            self.confidence = confidence
                    
                    # Create mock text blocks from chunk content
                    if chunk['type'] == 'text':
                        text_blocks = [MockTextBlock(chunk['content'], 'text', chunk.get('confidence', 0.9))]
                        table_data = []
                    elif chunk['type'] == 'table':
                        text_blocks = []
                        table_data = [chunk['content']] if isinstance(chunk['content'], dict) else []
                    else:
                        text_blocks = [MockTextBlock(str(chunk['content']), 'unknown', chunk.get('confidence', 0.9))]
                        table_data = []
                    
                    prompt = self.agent.prompt_engineer.create_extraction_prompt(
                        text_blocks,
                        table_data,
                        {'chunk_type': chunk['type'], 'context': chunk.get('context', '')}
                    )
                    
                    print(f"🔍 DEBUG: Created prompt for chunk {i+1}")
                    
                    # Get LLM response
                    response = self.agent.llm.invoke(prompt)
                    
                    print(f"🔍 DEBUG: Got LLM response for chunk {i+1}")
                    print(f"🔍 DEBUG: LLM response content: {response.content[:200]}...")
                    
                    # Parse response
                    parsed_result = self.agent.response_parser.parse_response(response.content)
                    print(f"🔍 DEBUG: Parse result - is_valid: {parsed_result.is_valid}, data: {parsed_result.parsed_data}")
                    if parsed_result.is_valid and parsed_result.parsed_data:
                        parsed_data = parsed_result.parsed_data
                    else:
                        print(f"⚠️ Failed to parse chunk {i+1}: {parsed_result.error_messages}")
                        parsed_data = {}
                    
                    print(f"🔍 DEBUG: Parsed response for chunk {i+1}: {parsed_data}")
                    
                    chunk_results.append({
                        'chunk_index': i,
                        'chunk_type': chunk['type'],
                        'extracted_data': parsed_data,
                        'confidence': chunk.get('confidence', 0.8)
                    })
                    
                    print(f"✅ Chunk {i+1} processed successfully")
                    
                except Exception as e:
                    print(f"⚠️ Error processing chunk {i+1}: {e}")
                    print(f"🔍 DEBUG: Full error details: {type(e).__name__}: {str(e)}")
                    import traceback
                    print(f"🔍 DEBUG: Traceback: {traceback.format_exc()}")
                    
                    chunk_results.append({
                        'chunk_index': i,
                        'chunk_type': chunk['type'],
                        'extracted_data': {},
                        'confidence': 0.0,
                        'error': str(e)
                    })
            
            # Combine chunk results
            combined_data = self._combine_chunk_results(chunk_results)
            
            # Update state
            state.update({
                'chunks': chunks,
                'extracted_data': combined_data,
                'current_step': 'data_extracted'
            })
            
            print(f"✅ Data extraction completed with {len(chunk_results)} chunks")
            return state
            
        except Exception as e:
            error_msg = f"Error extracting data: {str(e)}"
            print(f"❌ {error_msg}")
            state['errors'].append(error_msg)
            state['current_step'] = 'error'
            return state
    
    def _create_intelligent_chunks(self, text_blocks: List, table_data: List, strategy: Dict) -> List[Dict]:
        """Create intelligent chunks from text and table data."""
        chunks = []
        chunk_size = strategy.get('chunk_size', 1000)
        max_chunks = strategy.get('max_chunks', 10)
        
        # Process text blocks
        for i, block in enumerate(text_blocks):
            print(f"🔍 DEBUG: Processing text block {i+1}: type={type(block)}")
            
            # Handle both TextBlock objects and dictionaries
            if hasattr(block, 'text'):
                text = block.text
                print(f"   - Using block.text: {text[:50]}...")
            elif isinstance(block, dict):
                text = block.get('text', '')
                print(f"   - Using block.get('text'): {text[:50]}...")
            else:
                text = str(block)
                print(f"   - Using str(block): {text[:50]}...")
            
            print(f"   - Final text length: {len(text)}")
            
            # Split large text blocks
            if len(text) > chunk_size:
                # Split into smaller chunks
                words = text.split()
                current_chunk = []
                current_length = 0
                
                for word in words:
                    if current_length + len(word) + 1 <= chunk_size:
                        current_chunk.append(word)
                        current_length += len(word) + 1
                    else:
                        # Save current chunk
                        if current_chunk:
                            chunks.append({
                                'type': 'text',
                                'content': ' '.join(current_chunk),
                                'page': getattr(block, 'page', i + 1),
                                'confidence': 0.9
                            })
                        
                        # Start new chunk
                        current_chunk = [word]
                        current_length = len(word)
                
                # Add remaining chunk
                if current_chunk:
                    chunks.append({
                        'type': 'text',
                        'content': ' '.join(current_chunk),
                        'page': getattr(block, 'page', i + 1),
                        'confidence': 0.9
                    })
            else:
                # Add entire block as chunk
                chunks.append({
                    'type': 'text',
                    'content': text,
                    'page': getattr(block, 'page', i + 1),
                    'confidence': 0.9
                })
        
        # Process table data
        for i, table in enumerate(table_data):
            table_text = str(table)
            
            if len(table_text) > chunk_size:
                # Split large tables
                chunks.append({
                    'type': 'table',
                    'content': table_text[:chunk_size],
                    'page': getattr(table, 'page', i + 1),
                    'confidence': 0.8,
                    'context': 'Table data (truncated)'
                })
            else:
                chunks.append({
                    'type': 'table',
                    'content': table_text,
                    'page': getattr(table, 'page', i + 1),
                    'confidence': 0.8
                })
        
        # Limit total chunks
        if len(chunks) > max_chunks:
            # Prioritize chunks by confidence and type
            chunks.sort(key=lambda x: (x['confidence'], 1 if x['type'] == 'table' else 0), reverse=True)
            chunks = chunks[:max_chunks]
        
        return chunks
    
    def _combine_chunk_results(self, chunk_results: List[Dict]) -> Dict[str, Any]:
        """Combine results from multiple chunks into comprehensive data."""
        combined_data = {}
        
        for result in chunk_results:
            chunk_data = result.get('extracted_data', {})
            confidence = result.get('confidence', 0.0)
            
            # Merge data with confidence weighting
            for key, value in chunk_data.items():
                if key not in combined_data:
                    combined_data[key] = value
                else:
                    # If key exists, use higher confidence value or merge lists
                    if isinstance(value, list) and isinstance(combined_data[key], list):
                        combined_data[key].extend(value)
                    elif confidence > 0.8:  # High confidence overrides
                        combined_data[key] = value
        
        return combined_data
    
    def _validate_and_refine(self, state: AgentState) -> AgentState:
        """
        Validate and refine extracted data.
        
        This node:
        1. Validates extracted data against schemas
        2. Identifies missing or incorrect fields
        3. Refines data quality
        4. Handles validation errors
        """
        print(f"🔍 Validating and refining extracted data...")
        
        try:
            extracted_data = state.get('extracted_data', {})
            print(f"🔍 DEBUG: Extracted data type: {type(extracted_data)}")
            print(f"🔍 DEBUG: Extracted data content: {extracted_data}")
            
            # Get extraction strategy from state or create a default one
            extraction_strategy = state.get('extraction_strategy', {
                'target_schema': {
                    'fields': [
                        {'name': 'document_type', 'type': 'string', 'required': False},
                        {'name': 'content_summary', 'type': 'string', 'required': False},
                        {'name': 'key_information', 'type': 'string', 'required': False}
                    ]
                }
            })
            
            print(f"🔍 DEBUG: Extraction strategy: {extraction_strategy}")
            
            # Validate data
            print(f"🔍 DEBUG: Calling data_validator.validate_extracted_data...")
            validation_results = self.agent.data_validator.validate_extracted_data(extracted_data, extraction_strategy)
            print(f"🔍 DEBUG: Validation results type: {type(validation_results)}")
            print(f"🔍 DEBUG: Validation results content: {validation_results}")
            
            if validation_results.is_valid:
                print(f"✅ Data validation passed")
                refined_data = extracted_data
            else:
                print(f"⚠️ Data validation issues found, refining...")
                
                # Refine data based on validation results
                refinement_prompt = self._create_refinement_prompt(extracted_data, validation_results)
                
                # Get LLM refinement
                response = self.agent.llm.invoke(refinement_prompt)
                
                # Parse refined data
                refined_result = self.agent.response_parser.parse_response(response.content)
                if refined_result.is_valid and refined_result.parsed_data:
                    refined_data = refined_result.parsed_data
                else:
                    print(f"⚠️ Failed to parse refined response: {refined_result.error_messages}")
                    refined_data = {}
                
                print(f"✅ Data refinement completed")
            
            # Update state
            state.update({
                'validation_results': validation_results,
                'extracted_data': refined_data,
                'current_step': 'data_validated'
            })
            
            return state
            
        except Exception as e:
            error_msg = f"Error validating data: {str(e)}"
            print(f"❌ {error_msg}")
            state['errors'].append(error_msg)
            state['current_step'] = 'error'
            return state
    
    def _create_refinement_prompt(self, extracted_data: Dict, validation_results) -> str:
        """Create prompt for data refinement."""
        # Handle both ValidationResult objects and dictionaries
        if hasattr(validation_results, 'issues'):
            issues = validation_results.issues
        else:
            issues = validation_results.get('issues', [])
        
        prompt = f"""Refine the following extracted data to address the identified validation issues.

Current Extracted Data:
{json.dumps(extracted_data, indent=2)}

Validation Issues:
{chr(10).join(f"- {issue}" for issue in issues)}

Please:
1. Fix any incorrect or missing data
2. Improve data quality and consistency
3. Ensure all required fields are properly populated
4. Maintain the same data structure and format

Respond with the refined data in the same JSON format."""
        
        return prompt
    
    def _format_response(self, state: AgentState) -> AgentState:
        """
        Format the final response.
        
        This node:
        1. Structures the final output
        2. Adds metadata and processing information
        3. Ensures consistent response format
        """
        print(f"📝 Formatting final response...")
        
        try:
            extracted_data = state.get('extracted_data', {})
            validation_results = state.get('validation_results', {})
            
            print(f"🔍 DEBUG: Extracted data for formatting: {extracted_data}")
            print(f"🔍 DEBUG: Validation results for formatting: {validation_results}")
            print(f"🔍 DEBUG: Validation results type: {type(validation_results)}")
            
            # Create final response
            final_response = {
                'extracted_data': extracted_data,
                'metadata': {
                    'file_path': state['file_path'],
                    'processing_steps': state['current_step'],
                    'validation_passed': validation_results.is_valid if hasattr(validation_results, 'is_valid') else validation_results.get('is_valid', False),
                    'total_chunks_processed': len(state.get('chunks', [])),
                    'text_blocks_count': len(state.get('text_blocks', [])),
                    'table_data_count': len(state.get('table_data', [])),
                    'errors': state.get('errors', [])
                },
                'success': len(state.get('errors', [])) == 0
            }
            
            print(f"🔍 DEBUG: Created final response: {final_response}")
            
            # Update state
            state.update({
                'final_response': final_response,
                'current_step': 'completed'
            })
            
            print(f"✅ Final response formatted successfully")
            return state
            
        except Exception as e:
            error_msg = f"Error formatting response: {str(e)}"
            print(f"❌ {error_msg}")
            state['errors'].append(error_msg)
            state['current_step'] = 'error'
            return state
