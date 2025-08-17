"""
Data Validator Module - Validates extracted data structure and content
"""

import re
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass


@dataclass
class ValidationResult:
    """Result of data validation"""
    is_valid: bool
    error_messages: List[str]
    warnings: List[str]
    validated_data: Optional[Dict[str, Any]] = None
    
    @property
    def issues(self) -> List[str]:
        """Get all validation issues (errors and warnings combined)."""
        return self.error_messages + self.warnings


class DataValidator:
    """Validates extracted data against schemas and business rules"""
    
    def __init__(self):
        """Initialize the data validator"""
        # Common validation patterns
        self.patterns = {
            "email": r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            "phone": r'^[\+]?[1-9][\d]{0,15}$',
            "date": r'^\d{4}-\d{2}-\d{2}$',
            "datetime": r'^\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2}',
            "url": r'^https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)$',
            "currency": r'^[\$€£¥]?\s*\d+([.,]\d{2})?$',
            "percentage": r'^\d+(\.\d+)?%?$',
            "postal_code": r'^\d{5}(-\d{4})?$',  # US format
            "ssn": r'^\d{3}-\d{2}-\d{4}$',  # US SSN format
            "credit_card": r'^\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}$'
        }
    
    def validate_data(self, 
                     data: Dict[str, Any], 
                     schema: Dict[str, Any],
                     business_rules: Optional[Dict[str, Any]] = None) -> ValidationResult:
        """
        Validate data against a schema and business rules
        
        Args:
            data: Data to validate
            schema: Schema definition
            business_rules: Additional business rule validations
            
        Returns:
            ValidationResult object
        """
        error_messages = []
        warnings = []
        
        try:
            # Basic schema validation
            schema_errors = self._validate_schema(data, schema)
            error_messages.extend(schema_errors)
            
            # Business rules validation
            if business_rules:
                rule_errors, rule_warnings = self._validate_business_rules(data, business_rules)
                error_messages.extend(rule_errors)
                warnings.extend(rule_warnings)
            
            # Data consistency validation
            consistency_errors = self._validate_data_consistency(data, schema)
            error_messages.extend(consistency_errors)
            
            is_valid = len(error_messages) == 0
            
            return ValidationResult(
                is_valid=is_valid,
                error_messages=error_messages,
                warnings=warnings,
                validated_data=data if is_valid else None
            )
            
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                error_messages=[f"Validation failed with error: {str(e)}"],
                warnings=[],
                validated_data=None
            )
    
    def validate_extracted_data(self, 
                               extracted_data: Dict[str, Any], 
                               extraction_strategy: Dict[str, Any]) -> ValidationResult:
        """
        Validate extracted data against the extraction strategy.
        
        This method is specifically designed for the LangGraph agent workflow.
        
        Args:
            extracted_data: Data extracted from the document
            extraction_strategy: Strategy used for extraction (includes target schema)
            
        Returns:
            ValidationResult object with validation status and issues
        """
        try:
            error_messages = []
            warnings = []
            
            # Handle different possible structures of extraction_strategy
            if not isinstance(extraction_strategy, dict):
                error_messages.append("Extraction strategy is not a valid dictionary")
                return ValidationResult(
                    is_valid=False,
                    error_messages=error_messages,
                    warnings=warnings,
                    validated_data=None
                )
            
            # Extract target schema from strategy - handle nested structure
            target_schema = {}
            if "target_schema" in extraction_strategy:
                target_schema = extraction_strategy["target_schema"]
            elif isinstance(extraction_strategy, dict) and any("target_schema" in str(v) for v in extraction_strategy.values()):
                # Look for nested target_schema
                for key, value in extraction_strategy.items():
                    if isinstance(value, dict) and "target_schema" in value:
                        target_schema = value["target_schema"]
                        break
            
            fields = target_schema.get("fields", []) if isinstance(target_schema, dict) else []
            
            # Validate required fields
            if isinstance(fields, list):
                for field in fields:
                    if not isinstance(field, dict):
                        continue
                        
                    field_name = field.get("name")
                    is_required = field.get("required", False)
                    field_type = field.get("type", "string")
                    
                    if is_required and field_name not in extracted_data:
                        error_messages.append(f"Required field '{field_name}' is missing")
                    elif field_name in extracted_data:
                        # Validate field type
                        type_error = self._validate_field_type(
                            extracted_data[field_name], 
                            field_type, 
                            field_name
                        )
                        if type_error:
                            error_messages.append(type_error)
            else:
                warnings.append("No valid fields definition found in extraction strategy")
            
            # Validate data completeness
            completeness_issues = self._validate_completeness(extracted_data, fields)
            error_messages.extend(completeness_issues)
            
            # Validate data consistency
            consistency_issues = self._validate_data_consistency(extracted_data, target_schema)
            error_messages.extend(consistency_issues)
            
            # Check for unexpected fields
            if isinstance(fields, list):
                expected_fields = {field.get("name") for field in fields if isinstance(field, dict)}
                unexpected_fields = set(extracted_data.keys()) - expected_fields
                if unexpected_fields:
                    warnings.append(f"Unexpected fields found: {', '.join(unexpected_fields)}")
            
            is_valid = len(error_messages) == 0
            
            return ValidationResult(
                is_valid=is_valid,
                error_messages=error_messages,
                warnings=warnings,
                validated_data=extracted_data if is_valid else None
            )
            
        except Exception as e:
            return ValidationResult(
                is_valid=False,
                error_messages=[f"Validation failed with error: {str(e)}"],
                warnings=[],
                validated_data=None
            )
    
    def _validate_field_type(self, value: Any, expected_type: str, field_name: str) -> Optional[str]:
        """Validate that a field value matches the expected type."""
        try:
            if expected_type == "string":
                if not isinstance(value, str):
                    return f"Field '{field_name}' should be string, got {type(value).__name__}"
            elif expected_type == "number":
                if not isinstance(value, (int, float)):
                    return f"Field '{field_name}' should be number, got {type(value).__name__}"
            elif expected_type == "boolean":
                if not isinstance(value, bool):
                    return f"Field '{field_name}' should be boolean, got {type(value).__name__}"
            elif expected_type == "array":
                if not isinstance(value, list):
                    return f"Field '{field_name}' should be array, got {type(value).__name__}"
            elif expected_type == "object":
                if not isinstance(value, dict):
                    return f"Field '{field_name}' should be object, got {type(value).__name__}"
            
            return None
        except Exception:
            return f"Field '{field_name}' type validation failed"
    
    def _validate_completeness(self, data: Dict[str, Any], fields: List[Dict[str, Any]]) -> List[str]:
        """Validate that required fields have meaningful values."""
        issues = []
        
        if not isinstance(fields, list):
            return [f"Invalid fields definition: expected list, got {type(fields).__name__}"]
        
        for field in fields:
            if not isinstance(field, dict):
                continue
                
            field_name = field.get("name")
            is_required = field.get("required", False)
            
            if is_required and field_name in data:
                value = data[field_name]
                
                # Check for empty or null values
                if value is None or value == "":
                    issues.append(f"Required field '{field_name}' has empty value")
                elif isinstance(value, list) and len(value) == 0:
                    issues.append(f"Required field '{field_name}' is an empty list")
                elif isinstance(value, dict) and len(value) == 0:
                    issues.append(f"Required field '{field_name}' is an empty object")
        
        return issues
    
    def _validate_schema(self, data: Dict[str, Any], schema: Dict[str, Any]) -> List[str]:
        """
        Validate data against the schema definition
        
        Args:
            data: Data to validate
            schema: Schema definition
            
        Returns:
            List of error messages
        """
        errors = []
        
        # Check required fields
        for field_name, field_info in schema.items():
            field_required = field_info.get("required", False)
            field_type = field_info.get("type")
            
            if field_required and field_name not in data:
                errors.append(f"Required field '{field_name}' is missing")
                continue
            
            if field_name in data:
                field_value = data[field_name]
                
                # Type validation
                if field_type and not self._check_type(field_value, field_type):
                    errors.append(f"Field '{field_name}' has wrong type. Expected {field_type}, got {type(field_value).__name__}")
                
                # Additional validations
                if field_value is not None:
                    # Length validation
                    if "min_length" in field_info and isinstance(field_value, str):
                        if len(field_value) < field_info["min_length"]:
                            errors.append(f"Field '{field_name}' is too short. Minimum length is {field_info['min_length']}")
                    
                    if "max_length" in field_info and isinstance(field_value, str):
                        if len(field_value) > field_info["max_length"]:
                            errors.append(f"Field '{field_name}' is too long. Maximum length is {field_info['max_length']}")
                    
                    # Range validation for numbers
                    if "min" in field_info and isinstance(field_value, (int, float)):
                        if field_value < field_info["min"]:
                            errors.append(f"Field '{field_name}' is too small. Minimum value is {field_info['min']}")
                    
                    if "max" in field_info and isinstance(field_value, (int, float)):
                        if field_value > field_info["max"]:
                            errors.append(f"Field '{field_name}' is too large. Maximum value is {field_info['max']}")
                    
                    # Enum validation
                    if "enum" in field_info:
                        if field_value not in field_info["enum"]:
                            errors.append(f"Field '{field_name}' has invalid value. Allowed values: {field_info['enum']}")
                    
                    # Pattern validation
                    if "pattern" in field_info and isinstance(field_value, str):
                        if not re.match(field_info["pattern"], field_value):
                            errors.append(f"Field '{field_name}' does not match required pattern")
                    
                    # Custom validation function
                    if "validator" in field_info and callable(field_info["validator"]):
                        try:
                            if not field_info["validator"](field_value):
                                errors.append(f"Field '{field_name}' failed custom validation")
                        except Exception as e:
                            errors.append(f"Field '{field_name}' custom validation error: {str(e)}")
                
                # Nested object validation
                if field_type == "object" and "properties" in field_info:
                    if isinstance(field_value, dict):
                        nested_errors = self._validate_schema(field_value, field_info["properties"])
                        errors.extend([f"{field_name}.{error}" for error in nested_errors])
                    else:
                        errors.append(f"Field '{field_name}' should be an object")
                
                # Array validation
                if field_type == "array" and "items" in field_info:
                    if isinstance(field_value, list):
                        for i, item in enumerate(field_value):
                            if field_info["items"]["type"] == "object":
                                item_errors = self._validate_schema(item, field_info["items"]["properties"])
                                errors.extend([f"{field_name}[{i}].{error}" for error in item_errors])
                            elif not self._check_type(item, field_info["items"]["type"]):
                                errors.append(f"Array item {i} in field '{field_name}' has wrong type")
                    else:
                        errors.append(f"Field '{field_name}' should be an array")
        
        return errors
    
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
    
    def _validate_business_rules(self, data: Dict[str, Any], rules: Dict[str, Any]) -> tuple[List[str], List[str]]:
        """
        Validate data against business rules
        
        Args:
            data: Data to validate
            rules: Business rules to apply
            
        Returns:
            Tuple of (errors, warnings)
        """
        errors = []
        warnings = []
        
        for rule_name, rule_config in rules.items():
            try:
                rule_type = rule_config.get("type")
                
                if rule_type == "conditional_required":
                    # Check if a field is required based on another field's value
                    condition_field = rule_config["field"]
                    condition_value = rule_config["value"]
                    required_field = rule_config["required_field"]
                    
                    if data.get(condition_field) == condition_value:
                        if required_field not in data or data[required_field] is None:
                            errors.append(f"Field '{required_field}' is required when '{condition_field}' is '{condition_value}'")
                
                elif rule_type == "value_range":
                    # Check if a field's value is within a valid range
                    field = rule_config["field"]
                    min_val = rule_config.get("min")
                    max_val = rule_config.get("max")
                    
                    if field in data and data[field] is not None:
                        value = data[field]
                        if isinstance(value, (int, float)):
                            if min_val is not None and value < min_val:
                                errors.append(f"Field '{field}' value {value} is below minimum {min_val}")
                            if max_val is not None and value > max_val:
                                errors.append(f"Field '{field}' value {value} is above maximum {max_val}")
                
                elif rule_type == "format_validation":
                    # Validate field format using patterns
                    field = rule_config["field"]
                    pattern_name = rule_config["pattern"]
                    
                    if field in data and data[field] is not None:
                        if pattern_name in self.patterns:
                            if not re.match(self.patterns[pattern_name], str(data[field])):
                                errors.append(f"Field '{field}' does not match expected {pattern_name} format")
                
                elif rule_type == "cross_field_validation":
                    # Validate relationships between fields
                    field1 = rule_config["field1"]
                    field2 = rule_config["field2"]
                    validation_type = rule_config["validation_type"]
                    
                    if field1 in data and field2 in data:
                        val1 = data[field1]
                        val2 = data[field2]
                        
                        if validation_type == "greater_than" and val1 <= val2:
                            errors.append(f"Field '{field1}' must be greater than '{field2}'")
                        elif validation_type == "less_than" and val1 >= val2:
                            errors.append(f"Field '{field1}' must be less than '{field2}'")
                        elif validation_type == "equal" and val1 != val2:
                            errors.append(f"Field '{field1}' must equal '{field2}'")
                
                elif rule_type == "custom_function":
                    # Execute custom validation function
                    validator_func = rule_config["function"]
                    if callable(validator_func):
                        try:
                            result = validator_func(data)
                            if not result:
                                errors.append(rule_config.get("error_message", f"Custom validation failed for rule '{rule_name}'"))
                        except Exception as e:
                            errors.append(f"Custom validation error for rule '{rule_name}': {str(e)}")
                
            except Exception as e:
                warnings.append(f"Business rule '{rule_name}' validation failed: {str(e)}")
        
        return errors, warnings
    
    def _validate_data_consistency(self, data: Dict[str, Any], schema: Dict[str, Any]) -> List[str]:
        """
        Validate data consistency across fields
        
        Args:
            data: Data to validate
            schema: Schema definition
            
        Returns:
            List of consistency error messages
        """
        errors = []
        
        # Ensure schema is a dictionary
        if not isinstance(schema, dict):
            return errors  # Skip consistency validation if schema is not a dict
        
        # Check for duplicate values in arrays
        for field_name, field_info in schema.items():
            if isinstance(field_info, dict) and field_info.get("type") == "array" and field_name in data:
                array_value = data[field_name]
                if isinstance(array_value, list):
                    # Check for duplicates if unique constraint is specified
                    if field_info.get("unique", False):
                        if len(array_value) != len(set(array_value)):
                            errors.append(f"Field '{field_name}' contains duplicate values but should be unique")
        
        # Check for logical inconsistencies
        # Example: if start_date and end_date exist, start_date should be before end_date
        if "start_date" in data and "end_date" in data:
            try:
                from datetime import datetime
                start = datetime.fromisoformat(data["start_date"].replace('Z', '+00:00'))
                end = datetime.fromisoformat(data["end_date"].replace('Z', '+00:00'))
                if start >= end:
                    errors.append("Start date must be before end date")
            except (ValueError, TypeError):
                pass  # Skip if dates are not in expected format
        
        return errors
    
    def create_schema_from_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a schema definition from sample data
        
        Args:
            data: Sample data to analyze
            
        Returns:
            Schema definition
        """
        schema = {}
        
        for field_name, field_value in data.items():
            field_info = {"type": self._infer_type(field_value)}
            
            # Add type-specific constraints
            if isinstance(field_value, str):
                field_info["min_length"] = 1
                field_info["max_length"] = len(field_value) * 2  # Reasonable upper bound
            
            elif isinstance(field_value, (int, float)):
                field_info["min"] = field_value * 0.5  # Reasonable lower bound
                field_info["max"] = field_value * 2    # Reasonable upper bound
            
            elif isinstance(field_value, list):
                if field_value:
                    field_info["items"] = {"type": self._infer_type(field_value[0])}
                    field_info["min_items"] = 0
                    field_info["max_items"] = len(field_value) * 2
            
            elif isinstance(field_value, dict):
                field_info["properties"] = self.create_schema_from_data(field_value)
            
            schema[field_name] = field_info
        
        return schema
    
    def _infer_type(self, value: Any) -> str:
        """
        Infer the type of a value
        
        Args:
            value: Value to analyze
            
        Returns:
            Inferred type string
        """
        if value is None:
            return "null"
        elif isinstance(value, bool):
            return "boolean"
        elif isinstance(value, int):
            return "integer"
        elif isinstance(value, float):
            return "number"
        elif isinstance(value, str):
            return "string"
        elif isinstance(value, list):
            return "array"
        elif isinstance(value, dict):
            return "object"
        else:
            return "string"  # Default fallback
    
    def validate_email(self, email: str) -> bool:
        """Validate email format"""
        return bool(re.match(self.patterns["email"], email))
    
    def validate_phone(self, phone: str) -> bool:
        """Validate phone number format"""
        return bool(re.match(self.patterns["phone"], phone))
    
    def validate_date(self, date: str) -> bool:
        """Validate date format (YYYY-MM-DD)"""
        return bool(re.match(self.patterns["date"], date))
    
    def validate_currency(self, amount: str) -> bool:
        """Validate currency amount format"""
        return bool(re.match(self.patterns["currency"], amount))
    
    def validate_credit_card(self, card_number: str) -> bool:
        """Validate credit card number format"""
        return bool(re.match(self.patterns["credit_card"], card_number))
    
    def get_validation_summary(self, result: ValidationResult) -> Dict[str, Any]:
        """
        Get a summary of validation results
        
        Args:
            result: ValidationResult object
            
        Returns:
            Summary dictionary
        """
        return {
            "is_valid": result.is_valid,
            "total_errors": len(result.error_messages),
            "total_warnings": len(result.warnings),
            "error_categories": self._categorize_errors(result.error_messages),
            "warning_categories": self._categorize_warnings(result.warnings),
            "success_rate": self._calculate_success_rate(result)
        }
    
    def _categorize_errors(self, errors: List[str]) -> Dict[str, int]:
        """Categorize errors by type"""
        categories = {}
        for error in errors:
            if "missing" in error.lower():
                categories["missing_fields"] = categories.get("missing_fields", 0) + 1
            elif "type" in error.lower():
                categories["type_errors"] = categories.get("type_errors", 0) + 1
            elif "validation" in error.lower():
                categories["validation_errors"] = categories.get("validation_errors", 0) + 1
            else:
                categories["other_errors"] = categories.get("other_errors", 0) + 1
        return categories
    
    def _categorize_warnings(self, warnings: List[str]) -> Dict[str, int]:
        """Categorize warnings by type"""
        categories = {}
        for warning in warnings:
            if "business_rule" in warning.lower():
                categories["business_rule_warnings"] = categories.get("business_rule_warnings", 0) + 1
            elif "format" in warning.lower():
                categories["format_warnings"] = categories.get("format_warnings", 0) + 1
            else:
                categories["other_warnings"] = categories.get("other_warnings", 0) + 1
        return categories
    
    def _calculate_success_rate(self, result: ValidationResult) -> float:
        """Calculate validation success rate"""
        total_checks = len(result.error_messages) + len(result.warnings)
        if total_checks == 0:
            return 1.0
        
        successful_checks = total_checks - len(result.error_messages)
        return successful_checks / total_checks
