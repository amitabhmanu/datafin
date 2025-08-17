"""
Response Parser Module - Parses LLM responses into JSON format
"""

import json
import re
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass


@dataclass
class ParsedResponse:
    """Represents a parsed LLM response"""
    is_valid: bool
    parsed_data: Optional[Dict[str, Any]]
    error_messages: List[str]
    raw_response: str


class ResponseParser:
    """Parses LLM responses and extracts structured data"""
    
    def __init__(self):
        """Initialize the response parser"""
        # Common JSON patterns that might appear in responses
        self.json_patterns = [
            r'```json\s*(\{.*?\})\s*```',  # JSON in code blocks
            r'```\s*(\{.*?\})\s*```',      # JSON in generic code blocks
            r'`(\{.*?\})`',                # JSON in inline code
            r'(\{.*\})',                   # Raw JSON object
            r'(\[.*\])',                   # Raw JSON array
        ]
        
        # Patterns to clean up common LLM response artifacts
        self.cleanup_patterns = [
            (r'^Here is the extracted data:\s*', ''),
            (r'^The extracted information is:\s*', ''),
            (r'^Based on the document:\s*', ''),
            (r'^I have extracted the following data:\s*', ''),
            (r'^Extracted data:\s*', ''),
            (r'^JSON output:\s*', ''),
            (r'^Output:\s*', ''),
            (r'^Result:\s*', ''),
            (r'\s*$', ''),  # Remove trailing whitespace
        ]
    
    def parse_response(self, response: str) -> ParsedResponse:
        """
        Parse an LLM response and extract JSON data
        
        Args:
            response: Raw response from the LLM
            
        Returns:
            ParsedResponse object containing parsing results
        """
        if not response or not response.strip():
            return ParsedResponse(
                is_valid=False,
                parsed_data=None,
                error_messages=["Empty or null response"],
                raw_response=response
            )
        
        # Clean up the response
        cleaned_response = self._clean_response(response)
        
        # Try to extract JSON using different methods
        parsed_data, error_messages = self._extract_json(cleaned_response)
        
        if parsed_data is not None:
            return ParsedResponse(
                is_valid=True,
                parsed_data=parsed_data,
                error_messages=[],
                raw_response=response
            )
        else:
            # Try advanced JSON extraction as last resort
            advanced_data = self._advanced_json_extraction(cleaned_response)
            if advanced_data:
                return ParsedResponse(
                    is_valid=True,
                    parsed_data=advanced_data,
                    error_messages=["Used advanced extraction method"],
                    raw_response=response
                )
            else:
                return ParsedResponse(
                    is_valid=False,
                    parsed_data=None,
                    error_messages=error_messages,
                    raw_response=response
                )
    
    def _clean_response(self, response: str) -> str:
        """
        Clean up common LLM response artifacts
        
        Args:
            response: Raw response string
            
        Returns:
            Cleaned response string
        """
        cleaned = response.strip()
        
        # Apply cleanup patterns
        for pattern, replacement in self.cleanup_patterns:
            cleaned = re.sub(pattern, replacement, cleaned, flags=re.IGNORECASE | re.MULTILINE)
        
        return cleaned.strip()
    
    def _extract_json(self, text: str) -> Tuple[Optional[Dict[str, Any]], List[str]]:
        """
        Extract JSON data from text using multiple methods.
        
        Args:
            text: Text to extract JSON from
            
        Returns:
            Tuple of (parsed_data, error_messages)
        """
        error_messages = []
        
        # Method 1: Try to find JSON in code blocks
        for pattern in self.json_patterns:
            try:
                matches = re.findall(pattern, text, re.DOTALL)
                for match in matches:
                    try:
                        parsed = json.loads(match)
                        if isinstance(parsed, (dict, list)):
                            return parsed, []
                    except json.JSONDecodeError as e:
                        error_messages.append(f"JSON in code block parsing failed: {e}")
                        continue
            except Exception as e:
                error_messages.append(f"Regex pattern matching failed: {e}")
                continue
        
        # Method 2: Try to extract and fix common JSON issues
        try:
            fixed_text = self._fix_common_json_issues(text)
            parsed = json.loads(fixed_text)
            if isinstance(parsed, (dict, list)):
                return parsed, []
        except json.JSONDecodeError as e:
            error_messages.append(f"Fixed JSON parsing failed: {e}")
        except Exception as e:
            error_messages.append(f"JSON fixing failed: {e}")
        
        # Method 3: Try to extract JSON from the entire text
        try:
            # Look for the first { and last } to extract JSON object
            start = text.find('{')
            end = text.rfind('}')
            
            if start != -1 and end != -1 and end > start:
                json_text = text[start:end+1]
                # Try to fix common issues
                fixed_json = self._fix_common_json_issues(json_text)
                parsed = json.loads(fixed_json)
                if isinstance(parsed, (dict, list)):
                    return parsed, []
        except json.JSONDecodeError as e:
            error_messages.append(f"Bracket-based JSON extraction failed: {e}")
        except Exception as e:
            error_messages.append(f"Bracket extraction failed: {e}")
        
        # Method 4: Try to parse as a list if object parsing failed
        try:
            start = text.find('[')
            end = text.rfind(']')
            
            if start != -1 and end != -1 and end > start:
                json_text = text[start:end+1]
                fixed_json = self._fix_common_json_issues(json_text)
                parsed = json.loads(fixed_json)
                if isinstance(parsed, list):
                    return parsed, []
        except json.JSONDecodeError as e:
            error_messages.append(f"List-based JSON extraction failed: {e}")
        except Exception as e:
            error_messages.append(f"List extraction failed: {e}")
        
        return None, error_messages
    
    def _advanced_json_extraction(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Advanced JSON extraction that can handle very malformed responses.
        
        Args:
            text: Text to extract JSON from
            
        Returns:
            Extracted data dictionary or None
        """
        try:
            # Look for key-value patterns in the text
            extracted_data = {}
            
            # Split into lines and process each line
            lines = text.split('\n')
            
            for line in lines:
                line = line.strip()
                
                # Skip empty lines and code blocks
                if not line or line.startswith('```') or line.startswith('`'):
                    continue
                
                # Look for key-value patterns
                # Pattern 1: "key": value
                if ':' in line and '"' in line:
                    try:
                        # Try to extract as JSON-like structure
                        colon_pos = line.find(':')
                        key_part = line[:colon_pos].strip()
                        value_part = line[colon_pos + 1:].strip()
                        
                        # Clean up key
                        key = key_part.strip('"').strip("'").strip()
                        if key:
                            # Clean up value
                            value = value_part.strip('"').strip("'").strip()
                            
                            # Convert value types
                            if value.lower() in ['null', 'none', 'n/a', '-', '']:
                                value = None
                            elif value.isdigit():
                                value = int(value)
                            elif value.replace('.', '').replace(',', '').isdigit():
                                value = float(value.replace(',', ''))
                            elif value.lower() == 'true':
                                value = True
                            elif value.lower() == 'false':
                                value = False
                            
                            extracted_data[key] = value
                    except:
                        continue
                
                # Pattern 2: key = value
                elif '=' in line and not line.startswith('```'):
                    try:
                        equal_pos = line.find('=')
                        key_part = line[:equal_pos].strip()
                        value_part = line[equal_pos + 1:].strip()
                        
                        key = key_part.strip('"').strip("'").strip()
                        if key:
                            value = value_part.strip('"').strip("'").strip()
                            
                            # Convert value types
                            if value.lower() in ['null', 'none', 'n/a', '-', '']:
                                value = None
                            elif value.isdigit():
                                value = int(value)
                            elif value.replace('.', '').replace(',', '').isdigit():
                                value = float(value.replace(',', ''))
                            elif value.lower() == 'true':
                                value = True
                            elif value.lower() == 'false':
                                value = False
                            
                            extracted_data[key] = value
                    except:
                        continue
            
            # Look for transaction patterns
            transaction_data = self._extract_transaction_patterns(text)
            if transaction_data:
                extracted_data['transactions'] = transaction_data
            
            # Look for account information patterns
            account_info = self._extract_account_patterns(text)
            if account_info:
                extracted_data.update(account_info)
            
            return extracted_data if extracted_data else None
            
        except Exception as e:
            return None
    
    def _extract_transaction_patterns(self, text: str) -> List[Dict[str, Any]]:
        """Extract transaction patterns from text."""
        transactions = []
        
        # Look for date patterns followed by transaction details
        import re
        date_pattern = r'(\d{2}-\d{2}-\d{4})'
        
        lines = text.split('\n')
        for i, line in enumerate(lines):
            date_match = re.search(date_pattern, line)
            if date_match:
                date = date_match.group(1)
                transaction = {'date': date}
                
                # Look for amounts in the same line or next few lines
                amount_pattern = r'(\d+(?:,\d+)*(?:\.\d{2})?)'
                amounts = re.findall(amount_pattern, line)
                
                if len(amounts) >= 2:
                    # Assume first amount is deposits, second is withdrawals
                    transaction['deposits'] = float(amounts[0].replace(',', ''))
                    transaction['withdrawals'] = float(amounts[1].replace(',', ''))
                elif len(amounts) == 1:
                    # Single amount - determine if deposit or withdrawal
                    amount = float(amounts[0].replace(',', ''))
                    if 'withdrawal' in line.lower() or 'debit' in line.lower():
                        transaction['withdrawals'] = amount
                        transaction['deposits'] = 0
                    else:
                        transaction['deposits'] = amount
                        transaction['withdrawals'] = 0
                
                # Extract mode/particulars
                if 'UPI' in line:
                    transaction['mode'] = 'UPI'
                    # Extract UPI details
                    upi_match = re.search(r'UPI/([^/\s]+)', line)
                    if upi_match:
                        transaction['particulars'] = upi_match.group(1)
                
                if transaction.get('deposits') or transaction.get('withdrawals'):
                    transactions.append(transaction)
        
        return transactions
    
    def _extract_account_patterns(self, text: str) -> Dict[str, Any]:
        """Extract account information patterns from text."""
        account_info = {}
        
        # Look for name patterns
        name_pattern = r'MR\.\s*([A-Z\s]+)'
        name_match = re.search(name_pattern, text)
        if name_match:
            account_info['name'] = name_match.group(1).strip()
        
        # Look for address patterns
        address_pattern = r'([A-Z\s]+,\s*[A-Z\s]+,\s*[A-Z\s]+,\s*[A-Z\s]+-\s*[A-Z\s]+-\s*\d{6})'
        address_match = re.search(address_pattern, text)
        if address_match:
            account_info['address'] = address_match.group(1).strip()
        
        # Look for account number patterns
        account_pattern = r'(\d{11,12})'
        account_match = re.search(account_pattern, text)
        if account_match:
            account_info['account_number'] = account_match.group(1)
        
        return account_info
    
    def _extract_json_boundaries(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Extract JSON by finding object boundaries
        
        Args:
            text: Text to search for JSON
            
        Returns:
            Parsed JSON data or None
        """
        try:
            # Find the first opening brace
            start = text.find('{')
            if start == -1:
                return None
            
            # Find the matching closing brace
            brace_count = 0
            end = start
            
            for i, char in enumerate(text[start:], start):
                if char == '{':
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        end = i + 1
                        break
            
            if brace_count == 0:
                json_str = text[start:end]
                return json.loads(json_str)
            
        except Exception:
            pass
        
        return None
    
    def _fix_common_json_issues(self, text: str) -> str:
        """
        Fix common JSON formatting issues.
        
        Args:
            text: Text to fix
            
        Returns:
            Fixed text
        """
        fixed = text
        
        # Fix unescaped quotes in strings
        fixed = re.sub(r'(?<!\\)"(?=.*?":)', r'\\"', fixed)
        
        # Fix missing quotes around keys
        fixed = re.sub(r'([{,])\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1 "\2":', fixed)
        
        # Fix trailing commas
        fixed = re.sub(r',\s*}', '}', fixed)
        fixed = re.sub(r',\s*]', ']', fixed)
        
        # Fix missing quotes around string values
        fixed = re.sub(r':\s*([^"][^,}\]]*[^,\s}\]])', r': "\1"', fixed)
        
        # Fix newlines in strings
        fixed = fixed.replace('\n', '\\n')
        fixed = fixed.replace('\r', '\\r')
        fixed = fixed.replace('\t', '\\t')
        
        return fixed
    
    def validate_json_structure(self, data: Any, expected_schema: Optional[Dict[str, Any]] = None) -> tuple[bool, List[str]]:
        """
        Validate the structure of parsed JSON data
        
        Args:
            data: Parsed JSON data
            expected_schema: Expected schema for validation
            
        Returns:
            Tuple of (is_valid, validation_messages)
        """
        validation_messages = []
        
        # Basic validation
        if not isinstance(data, (dict, list)):
            validation_messages.append("Data is not a dictionary or array")
            return False, validation_messages
        
        # Schema validation if provided
        if expected_schema and isinstance(data, dict):
            schema_validation, schema_messages = self._validate_against_schema(data, expected_schema)
            if not schema_validation:
                validation_messages.extend(schema_messages)
        
        is_valid = len(validation_messages) == 0
        return is_valid, validation_messages
    
    def _validate_against_schema(self, data: Dict[str, Any], schema: Dict[str, Any]) -> tuple[bool, List[str]]:
        """
        Validate data against a JSON schema
        
        Args:
            data: Data to validate
            schema: Schema to validate against
            
        Returns:
            Tuple of (is_valid, validation_messages)
        """
        validation_messages = []
        
        # Simple schema validation
        for field, field_info in schema.items():
            if field_info.get("required", False) and field not in data:
                validation_messages.append(f"Required field '{field}' is missing")
            
            if field in data:
                expected_type = field_info.get("type")
                if expected_type:
                    if not self._check_type(data[field], expected_type):
                        validation_messages.append(f"Field '{field}' has wrong type. Expected {expected_type}")
        
        is_valid = len(validation_messages) == 0
        return is_valid, validation_messages
    
    def _check_type(self, value: Any, expected_type: str) -> bool:
        """
        Check if a value matches the expected type
        
        Args:
            value: Value to check
            expected_type: Expected type string
            
        Returns:
            True if type matches
        """
        type_mapping = {
            "string": str,
            "number": (int, float),
            "integer": int,
            "boolean": bool,
            "array": list,
            "object": dict,
            "null": type(None)
        }
        
        if expected_type in type_mapping:
            expected = type_mapping[expected_type]
            if isinstance(expected, tuple):
                return isinstance(value, expected)
            else:
                return isinstance(value, expected)
        
        return True  # Unknown type, assume valid
    
    def extract_specific_fields(self, data: Dict[str, Any], field_paths: List[str]) -> Dict[str, Any]:
        """
        Extract specific fields from parsed data using dot notation
        
        Args:
            data: Parsed JSON data
            field_paths: List of field paths (e.g., ["user.name", "user.age"])
            
        Returns:
            Dictionary containing extracted fields
        """
        extracted = {}
        
        for field_path in field_paths:
            try:
                value = self._get_nested_value(data, field_path)
                if value is not None:
                    extracted[field_path] = value
            except Exception:
                continue
        
        return extracted
    
    def _get_nested_value(self, data: Any, field_path: str) -> Any:
        """
        Get a nested value using dot notation
        
        Args:
            data: Data to search in
            field_path: Field path (e.g., "user.address.city")
            
        Returns:
            Value at the specified path or None
        """
        keys = field_path.split('.')
        current = data
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            elif isinstance(current, list) and key.isdigit():
                index = int(key)
                if 0 <= index < len(current):
                    current = current[index]
                else:
                    return None
            else:
                return None
        
        return current
    
    def format_for_display(self, data: Any, indent: int = 2) -> str:
        """
        Format parsed data for display
        
        Args:
            data: Data to format
            indent: Indentation level
            
        Returns:
            Formatted string
        """
        try:
            return json.dumps(data, indent=indent, ensure_ascii=False, default=str)
        except Exception:
            return str(data)
