"""
Data Validation Module - Validates incoming data against defined rules
"""
from typing import Dict, Any, List, Optional
from utils import DataUtils, ValidationResult
from logger import get_logger
from config import VALIDATION_CONFIG


class DataValidator:
    """Validates incoming data against configured rules and schemas"""
    
    def __init__(self, config: Dict = None):
        self.config = config or VALIDATION_CONFIG
        self.logger = get_logger()
    
    def validate(self, data: Dict[str, Any], strict: bool = None) -> ValidationResult:
        """
        Perform comprehensive validation on data
        
        Args:
            data: Dictionary of data to validate
            strict: If True, enforce strict validation rules
        
        Returns:
            ValidationResult object with validation status and details
        """
        strict = strict if strict is not None else self.config.get('strict_mode', True)
        
        # Check for None/empty data
        if data is None:
            return ValidationResult(False, "Data is None")
        
        if not isinstance(data, dict):
            return ValidationResult(False, "Data must be a dictionary")
        
        if not data:
            return ValidationResult(False, "Data dictionary is empty")
        
        errors = []
        warnings = []
        
        # Check required fields
        errors.extend(self._validate_required_fields(data))
        
        # Check data types
        type_valid, type_errors = self._validate_data_types(data)
        if not type_valid:
            errors.extend(type_errors)
        
        # Check field lengths
        warnings.extend(self._validate_field_lengths(data))
        
        # Check for null values if not allowed
        if not self.config.get('allow_null', False):
            null_fields = DataUtils.detect_null_or_empty(data)
            if null_fields and strict:
                errors.append(f"Null or empty fields found: {null_fields}")
        
        # Determine overall validity
        is_valid = len(errors) == 0
        
        message = "Validation passed" if is_valid else f"Validation failed: {len(errors)} error(s)"
        
        result = ValidationResult(
            is_valid=is_valid,
            message=message,
            details={
                'errors': errors,
                'warnings': warnings,
                'data_completeness': DataUtils.calculate_completeness(data)
            }
        )
        
        self.logger.info(f"Data validation: {message}")
        return result
    
    def _validate_required_fields(self, data: Dict) -> List[str]:
        """Validate that all required fields are present"""
        errors = []
        required_fields = self.config.get('required_fields', [])
        
        for field in required_fields:
            if field not in data:
                errors.append(f"Required field '{field}' is missing")
        
        return errors
    
    def _validate_data_types(self, data: Dict) -> tuple:
        """Validate data types against expected types"""
        expected_types = self.config.get('data_types', {})
        
        if not expected_types:
            return True, []
        
        return DataUtils.validate_data_types(data, expected_types)
    
    def _validate_field_lengths(self, data: Dict) -> List[str]:
        """Validate string field lengths"""
        warnings = []
        max_length = self.config.get('max_string_length', 1000)
        
        for key, value in data.items():
            if isinstance(value, str) and len(value) > max_length:
                warnings.append(
                    f"Field '{key}' exceeds max length ({len(value)} > {max_length})"
                )
        
        return warnings
    
    def validate_batch(self, data_list: List[Dict]) -> List[ValidationResult]:
        """Validate a batch of data records"""
        results = []
        for idx, data in enumerate(data_list):
            result = self.validate(data)
            result.details['record_index'] = idx
            results.append(result)
        
        valid_count = sum(1 for r in results if r.is_valid)
        self.logger.info(f"Batch validation: {valid_count}/{len(data_list)} records valid")
        
        return results
    
    def update_config(self, new_config: Dict):
        """Update validation configuration"""
        self.config.update(new_config)
        self.logger.info(f"Validation config updated: {new_config}")
    
    def set_required_fields(self, fields: List[str]):
        """Set the list of required fields"""
        self.config['required_fields'] = fields
        self.logger.info(f"Required fields set to: {fields}")
    
    def set_data_types(self, types_dict: Dict[str, type]):
        """Set expected data types"""
        self.config['data_types'] = types_dict
        self.logger.info(f"Data types configured: {list(types_dict.keys())}")


class SchemaValidator:
    """Validates data against a defined schema"""
    
    def __init__(self):
        self.logger = get_logger()
    
    def validate_schema(self, data: Dict, schema: Dict) -> ValidationResult:
        """
        Validate data against a JSON schema-like structure
        
        Schema format:
        {
            'field_name': {
                'type': str,
                'required': True,
                'min_length': 1,
                'max_length': 100,
                'pattern': regex_pattern (optional)
            }
        }
        """
        errors = []
        
        for field_name, field_schema in schema.items():
            if field_schema.get('required', False) and field_name not in data:
                errors.append(f"Required field '{field_name}' is missing")
                continue
            
            if field_name not in data:
                continue
            
            value = data[field_name]
            expected_type = field_schema.get('type')
            
            # Type checking
            if expected_type and not isinstance(value, expected_type):
                errors.append(
                    f"Field '{field_name}': expected {expected_type.__name__}, "
                    f"got {type(value).__name__}"
                )
                continue
            
            # String validations
            if isinstance(value, str):
                min_len = field_schema.get('min_length')
                max_len = field_schema.get('max_length')
                
                if min_len and len(value) < min_len:
                    errors.append(
                        f"Field '{field_name}': length {len(value)} < {min_len}"
                    )
                
                if max_len and len(value) > max_len:
                    errors.append(
                        f"Field '{field_name}': length {len(value)} > {max_len}"
                    )
        
        is_valid = len(errors) == 0
        return ValidationResult(
            is_valid=is_valid,
            message="Schema validation passed" if is_valid else "Schema validation failed",
            details={'errors': errors}
        )
