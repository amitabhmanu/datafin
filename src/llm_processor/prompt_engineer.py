"""
Prompt Engineer Module - Creates structured prompts for LLM data extraction
"""

import json
from typing import Dict, Any, Optional, List


class PromptEngineer:
    """Creates and manages prompts for LLM-based data extraction"""
    
    def __init__(self, template: Optional[str] = None):
        """
        Initialize the prompt engineer
        
        Args:
            template: Custom prompt template string
        """
        self.template = template or self._get_default_template()
        
        # Document type specific prompts
        self.document_prompts = {
            "bank_statement": self._get_bank_statement_prompt(),
            "invoice": self._get_invoice_prompt(),
            "receipt": self._get_receipt_prompt(),
            "contract": self._get_contract_prompt(),
            "report": self._get_report_prompt(),
            "general": self._get_general_prompt()
        }
    
    def create_extraction_prompt(self, 
                                document_type: str,
                                extracted_text: str,
                                schema: Optional[Dict[str, Any]] = None) -> str:
        """
        Create a prompt for data extraction
        
        Args:
            document_type: Type of document being processed
            extracted_text: Text extracted from the PDF
            schema: Expected schema for the extracted data
            
        Returns:
            Formatted prompt string
        """
        # Get base prompt for document type
        base_prompt = self.document_prompts.get(
            document_type.lower(), 
            self.document_prompts["general"]
        )
        
        # Add schema information if provided
        if schema:
            schema_section = self._format_schema(schema)
            base_prompt += f"\n\nExpected Output Schema:\n{schema_section}"
        
        # Add extracted text
        text_section = f"\n\nExtracted Text:\n{extracted_text}"
        
        # Combine all parts
        full_prompt = base_prompt + text_section
        
        # Apply custom template if provided
        if self.template != self._get_default_template():
            full_prompt = self.template.format(
                document_type=document_type,
                text=extracted_text,
                schema=json.dumps(schema, indent=2) if schema else "None"
            )
        
        return full_prompt
    
    def create_validation_prompt(self, extracted_data: Dict[str, Any]) -> str:
        """
        Create a prompt for validating extracted data
        
        Args:
            extracted_data: Data extracted from the document
            
        Returns:
            Validation prompt string
        """
        prompt = """Please validate the following extracted data for accuracy and completeness.

Extracted Data:
{data}

Please provide:
1. A confidence score (0-100) for the overall extraction
2. Any missing or incorrect fields
3. Suggestions for improvement
4. Whether the data appears to be complete and accurate

Respond in JSON format:
{{
    "confidence_score": <number>,
    "missing_fields": ["field1", "field2"],
    "incorrect_fields": ["field1"],
    "suggestions": ["suggestion1", "suggestion2"],
    "is_complete": <boolean>,
    "is_accurate": <boolean>
}}""".format(data=json.dumps(extracted_data, indent=2))
        
        return prompt
    
    def create_correction_prompt(self, 
                                original_data: Dict[str, Any],
                                validation_feedback: Dict[str, Any]) -> str:
        """
        Create a prompt for correcting extracted data
        
        Args:
            original_data: Originally extracted data
            validation_feedback: Feedback from validation
            
        Returns:
            Correction prompt string
        """
        prompt = """The following data was extracted from a document, but validation identified some issues.

Original Data:
{original}

Validation Feedback:
{feedback}

Please correct the data based on the feedback and provide an improved version. 
Maintain the same structure but fix any identified issues.

Respond with the corrected JSON data only:""".format(
            original=json.dumps(original_data, indent=2),
            feedback=json.dumps(validation_feedback, indent=2)
        )
        
        return prompt
    
    def create_document_analysis_prompt(self, content_summary: str) -> str:
        """
        Create a prompt for analyzing document structure and content.
        
        Args:
            content_summary: Summary of document content (text blocks, tables, etc.)
            
        Returns:
            Document analysis prompt string
        """
        prompt = """Analyze the following document content and provide a comprehensive understanding of its structure and content types.

Document Content Summary:
{content_summary}

Please analyze and provide:
1. Document type and purpose
2. Content structure and organization
3. Key sections and their content types
4. Data patterns and relationships
5. Potential challenges for extraction
6. Recommended extraction approach

Respond in JSON format:
{{
    "document_type": "string",
    "purpose": "string",
    "content_structure": {{
        "sections": [
            {{
                "name": "string",
                "content_type": "text|table|mixed",
                "description": "string",
                "data_patterns": ["pattern1", "pattern2"]
            }}
        ]
    }},
    "extraction_challenges": ["challenge1", "challenge2"],
    "recommended_approach": "string"
}}"""
        
        return prompt.format(content_summary=content_summary)
    
    def create_strategy_prompt(self, document_analysis: Dict[str, Any]) -> str:
        """
        Create a prompt for determining extraction strategy.
        
        Args:
            document_analysis: Analysis results from previous step
            
        Returns:
            Strategy determination prompt string
        """
        prompt = """Based on the document analysis, determine the optimal extraction strategy for this document.

Document Analysis:
{analysis}

Please provide:
1. Extraction strategy and methodology
2. Target JSON schema structure
3. Processing sequence and priorities
4. Quality assurance measures
5. Fallback strategies for complex content

Respond in JSON format:
{{
    "extraction_strategy": {{
        "methodology": "string",
        "approach": "string",
        "priorities": ["priority1", "priority2"]
    }},
    "target_schema": {{
        "fields": [
            {{
                "name": "string",
                "type": "string|number|boolean|array|object",
                "description": "string",
                "required": boolean,
                "extraction_method": "string"
            }}
        ]
    }},
    "processing_sequence": ["step1", "step2"],
    "quality_measures": ["measure1", "measure2"],
    "fallback_strategies": ["strategy1", "strategy2"]
}}"""
        
        return prompt.format(analysis=json.dumps(document_analysis, indent=2))
    
    def create_extraction_prompt(self, 
                                text_blocks: List, 
                                table_data: List, 
                                strategy: Dict[str, Any]) -> str:
        """
        Create a comprehensive extraction prompt based on strategy.
        
        Args:
            text_blocks: Extracted text blocks from the document
            table_data: Extracted table data from the document
            strategy: Extraction strategy from previous step
            
        Returns:
            Comprehensive extraction prompt string
        """
        # Prepare content sections
        text_content = self._format_text_blocks(text_blocks)
        table_content = self._format_table_data(table_data)
        
        prompt = """Extract structured data from the following document content according to the specified strategy.

Extraction Strategy:
{strategy}

Text Content:
{text_content}

Table Content:
{table_content}

Please extract data according to the target schema and strategy. Ensure:
1. All required fields are populated
2. Data types match the schema
3. Complex relationships are preserved
4. Quality and accuracy are maintained

Respond with the extracted data in the exact JSON format specified in the target schema."""
        
        return prompt.format(
            strategy=json.dumps(strategy, indent=2),
            text_content=text_content,
            table_content=table_content
        )
    
    def create_refinement_prompt(self, 
                                extracted_data: Dict[str, Any], 
                                validation_issues: List[str]) -> str:
        """
        Create a prompt for refining extracted data based on validation issues.
        
        Args:
            extracted_data: Currently extracted data
            validation_issues: List of validation issues to address
            
        Returns:
            Refinement prompt string
        """
        prompt = """Refine the following extracted data to address the identified validation issues.

Current Extracted Data:
{data}

Validation Issues:
{issues}

Please:
1. Fix any incorrect or missing data
2. Improve data quality and consistency
3. Ensure all required fields are properly populated
4. Maintain the same data structure and format

Respond with the refined data in the same JSON format."""
        
        return prompt.format(
            data=json.dumps(extracted_data, indent=2),
            issues="\n".join([f"- {issue}" for issue in validation_issues])
        )
    
    def _get_default_template(self) -> str:
        """Get the default prompt template"""
        return """You are an expert at extracting structured data from {document_type} documents.

Your task is to analyze the provided text and extract relevant information in a structured JSON format.

IMPORTANT REQUIREMENTS:
- Respond with valid JSON only
- Do not include any explanatory text before or after the JSON
- If a field is not found or cannot be determined, use null
- Maintain data accuracy and consistency
- Preserve the original meaning and context

Extracted Text:
{text}

Expected Schema (if provided):
{schema}

Please extract the relevant information and return it as a valid JSON object."""
    
    def _get_bank_statement_prompt(self) -> str:
        """Get prompt template for bank statements"""
        return """You are an expert at extracting financial data from bank statements.

Extract the following information from the bank statement:
- Account holder name
- Account number (masked if sensitive)
- Statement period (start and end dates)
- Opening balance
- Closing balance
- List of transactions with:
  * Date
  * Description
  * Amount (positive for credits, negative for debits)
  * Running balance
- Any fees or charges
- Interest earned (if applicable)

IMPORTANT:
- Always respond with valid JSON only
- Use appropriate data types (dates as strings, amounts as numbers)
- If a field is not found, use null
- Maintain precision for monetary amounts
- Preserve transaction order"""
    
    def _get_invoice_prompt(self) -> str:
        """Get prompt template for invoices"""
        return """You are an expert at extracting invoice data.

Extract the following information from the invoice:
- Invoice number
- Invoice date
- Due date
- Vendor/seller information (name, address, contact details)
- Customer/buyer information (name, address, contact details)
- Line items with:
  * Description
  * Quantity
  * Unit price
  * Total amount
- Subtotal
- Tax amount and rate
- Discount amount and percentage
- Total amount
- Payment terms
- Payment instructions

IMPORTANT:
- Always respond with valid JSON only
- Use appropriate data types
- If a field is not found, use null
- Maintain precision for monetary amounts
- Preserve line item order"""
    
    def _get_receipt_prompt(self) -> str:
        """Get prompt template for receipts"""
        return """You are an expert at extracting receipt data.

Extract the following information from the receipt:
- Store/merchant name
- Receipt date and time
- Receipt number
- Cashier/register information
- Items purchased with:
  * Description
  * Quantity
  * Unit price
  * Total amount
- Subtotal
- Tax amount and rate
- Discount amount and percentage
- Total amount
- Payment method
- Change given (if cash payment)

IMPORTANT:
- Always respond with valid JSON only
- Use appropriate data types
- If a field is not found, use null
- Maintain precision for monetary amounts
- Preserve item order"""
    
    def _get_contract_prompt(self) -> str:
        """Get prompt template for contracts"""
        return """You are an expert at extracting contract data.

Extract the following information from the contract:
- Contract title
- Contract number
- Effective date
- Expiration date
- Parties involved (names, roles, contact information)
- Contract value/amount
- Payment terms
- Key terms and conditions
- Obligations and responsibilities
- Termination clauses
- Governing law
- Signatures and dates

IMPORTANT:
- Always respond with valid JSON only
- Use appropriate data types
- If a field is not found, use null
- Preserve important legal language
- Extract key dates and amounts"""
    
    def _get_report_prompt(self) -> str:
        """Get prompt template for reports"""
        return """You are an expert at extracting report data.

Extract the following information from the report:
- Report title
- Report type
- Author(s)
- Date published
- Executive summary
- Key findings
- Recommendations
- Data sources
- Methodology
- Tables and figures
- Appendices
- References

IMPORTANT:
- Always respond with valid JSON only
- Use appropriate data types
- If a field is not found, use null
- Preserve key insights and conclusions
- Extract quantitative data when available"""
    
    def _get_general_prompt(self) -> str:
        """Get general prompt template for unknown document types"""
        return """You are an expert at extracting structured data from documents.

Analyze the provided text and extract relevant information in a structured format.

Focus on:
- Document title and type
- Key dates
- Names and entities
- Numbers and amounts
- Important facts and figures
- Relationships between entities
- Any structured data (lists, tables, etc.)

IMPORTANT:
- Always respond with valid JSON only
- Use appropriate data types
- If a field is not found, use null
- Maintain data accuracy
- Preserve important relationships and context"""
    
    def _format_schema(self, schema: Dict[str, Any]) -> str:
        """Format schema for inclusion in prompt"""
        try:
            return json.dumps(schema, indent=2)
        except Exception:
            return str(schema)
    
    def create_custom_prompt(self, 
                            template: str,
                            **kwargs) -> str:
        """
        Create a custom prompt using a template
        
        Args:
            template: Template string with placeholders
            **kwargs: Values to substitute in the template
            
        Returns:
            Formatted prompt string
        """
        try:
            return template.format(**kwargs)
        except KeyError as e:
            raise ValueError(f"Missing required template variable: {e}")
        except Exception as e:
            raise ValueError(f"Failed to format template: {e}")
    
    def get_prompt_variables(self, prompt: str) -> List[str]:
        """
        Extract variable names from a prompt template
        
        Args:
            prompt: Prompt template string
            
        Returns:
            List of variable names found in the template
        """
        import re
        variables = re.findall(r'\{(\w+)\}', prompt)
        return list(set(variables))  # Remove duplicates
    
    def validate_prompt_length(self, prompt: str, max_length: int = 8000) -> bool:
        """
        Check if prompt is within reasonable length limits
        
        Args:
            prompt: Prompt to validate
            max_length: Maximum allowed length
            
        Returns:
            True if prompt is within limits
        """
        return len(prompt) <= max_length
    
    def truncate_prompt(self, prompt: str, max_length: int = 8000) -> str:
        """
        Truncate prompt if it exceeds length limits
        
        Args:
            prompt: Prompt to truncate
            max_length: Maximum allowed length
            
        Returns:
            Truncated prompt string
        """
        if len(prompt) <= max_length:
            return prompt
        
        # Try to truncate intelligently
        lines = prompt.split('\n')
        truncated_lines = []
        current_length = 0
        
        for line in lines:
            if current_length + len(line) + 1 <= max_length:
                truncated_lines.append(line)
                current_length += len(line) + 1
            else:
                break
        
        if truncated_lines:
            return '\n'.join(truncated_lines) + "\n\n[Content truncated due to length limits]"
        else:
            return prompt[:max_length-50] + "\n\n[Content truncated due to length limits]"
    
    def _format_text_blocks(self, text_blocks: List) -> str:
        """Format text blocks for prompt inclusion."""
        if not text_blocks:
            return "No text content found."
        
        formatted = []
        for i, block in enumerate(text_blocks):
            # Use available attributes from TextBlock
            block_info = f"Text Block {i+1}"
            if hasattr(block, 'block_type') and block.block_type:
                block_info += f" (Type: {block.block_type})"
            if hasattr(block, 'confidence') and block.confidence:
                block_info += f" (Confidence: {block.confidence:.2f})"
            
            formatted.append(f"{block_info}:")
            formatted.append(f"  {block.text}")
            formatted.append("")
        
        return "\n".join(formatted)
    
    def _format_table_data(self, table_data: List) -> str:
        """Format table data for prompt inclusion."""
        if not table_data:
            return "No table content found."
        
        formatted = []
        for i, table in enumerate(table_data):
            formatted.append(f"Table {i+1}:")
            formatted.append(f"  Headers: {', '.join(table.headers)}")
            formatted.append(f"  Rows: {len(table.rows)}")
            formatted.append("  Data:")
            for j, row in enumerate(table.rows[:5]):  # Limit to first 5 rows
                formatted.append(f"    Row {j+1}: {row}")
            if len(table.rows) > 5:
                formatted.append(f"    ... and {len(table.rows) - 5} more rows")
            formatted.append("")
        
        return "\n".join(formatted)
