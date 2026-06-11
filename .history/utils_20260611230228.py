"""
Utility functions for data processing and comparison
"""
from typing import Any, Dict, List, Tuple
from difflib import SequenceMatcher
import hashlib
import json


class DataUtils:
    """Utility class for data processing operations"""
    
    @staticmethod
    def normalize_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize data for consistent comparison
        - Convert to lowercase strings
        - Remove extra whitespace
        - Sort keys for consistency
        """
        normalized = {}
        for key, value in data.items():
            if isinstance(value, str):
                normalized[key] = value.strip().lower()
            elif isinstance(value, (int, float)):
                normalized[key] = value
            elif isinstance(value, bool):
                normalized[key] = value
            elif isinstance(value, list):
                normalized[key] = sorted([
                    v.lower() if isinstance(v, str) else v for v in value
                ])
            else:
                normalized[key] = value
        return normalized
    
    @staticmethod
    def generate_hash(data: Dict[str, Any]) -> str:
        """Generate a hash for data fingerprinting"""
        normalized = DataUtils.normalize_data(data)
        json_str = json.dumps(normalized, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()
    
    @staticmethod
    def calculate_similarity(str1: str, str2: str) -> float:
        """
        Calculate similarity between two strings using SequenceMatcher
        Returns a value between 0 and 1, where 1 is identical
        """
        matcher = SequenceMatcher(None, str1, str2)
        return matcher.ratio()
    
    @staticmethod
    def calculate_field_similarity(data1: Dict, data2: Dict) -> float:
        """
        Calculate average similarity across all fields
        Returns a value between 0 and 1
        """
        if not data1 or not data2:
            return 0.0
        
        similarities = []
        all_keys = set(data1.keys()) & set(data2.keys())
        
        for key in all_keys:
            val1 = str(data1.get(key, "")).lower()
            val2 = str(data2.get(key, "")).lower()
            
            if val1 or val2:
                sim = DataUtils.calculate_similarity(val1, val2)
                similarities.append(sim)
        
        return sum(similarities) / len(similarities) if similarities else 0.0
    
    @staticmethod
    def extract_key_fields(data: Dict, key_fields: List[str]) -> Dict:
        """Extract only specified key fields from data"""
        return {key: data.get(key) for key in key_fields if key in data}
    
    @staticmethod
    def detect_null_or_empty(data: Dict) -> List[str]:
        """Identify fields that are null or empty"""
        empty_fields = []
        for key, value in data.items():
            if value is None or value == "" or value == [] or value == {}:
                empty_fields.append(key)
        return empty_fields
    
    @staticmethod
    def validate_data_types(data: Dict, expected_types: Dict[str, type]) -> Tuple[bool, List[str]]:
        """
        Validate data types against expected types
        Returns (is_valid, list_of_errors)
        """
        errors = []
        for field, expected_type in expected_types.items():
            if field in data:
                if not isinstance(data[field], expected_type):
                    errors.append(
                        f"Field '{field}' has type {type(data[field]).__name__}, "
                        f"expected {expected_type.__name__}"
                    )
        
        return len(errors) == 0, errors
    
    @staticmethod
    def merge_duplicates(primary_data: Dict, duplicate_data: Dict) -> Dict:
        """
        Merge duplicate entries, keeping primary data and filling gaps from duplicate
        """
        merged = primary_data.copy()
        for key, value in duplicate_data.items():
            if key not in merged or merged[key] is None:
                merged[key] = value
        return merged
    
    @staticmethod
    def calculate_completeness(data: Dict) -> float:
        """
        Calculate data completeness as percentage of non-null fields
        Returns a value between 0 and 1
        """
        if not data:
            return 0.0
        
        non_empty = sum(
            1 for value in data.values() 
            if value is not None and value != "" and value != [] and value != {}
        )
        return non_empty / len(data)


class ValidationResult:
    """Result class for validation operations"""
    
    def __init__(self, is_valid: bool, message: str, details: Dict = None):
        self.is_valid = is_valid
        self.message = message
        self.details = details or {}
    
    def __str__(self):
        return f"Valid: {self.is_valid} | Message: {self.message}"
    
    def __repr__(self):
        return f"ValidationResult(is_valid={self.is_valid}, message='{self.message}')"
    
    def to_dict(self):
        return {
            'is_valid': self.is_valid,
            'message': self.message,
            'details': self.details
        }


class DuplicateResult:
    """Result class for duplicate detection operations"""
    
    def __init__(self, is_duplicate: bool, similarity: float, 
                 matching_record: Dict = None, reason: str = ""):
        self.is_duplicate = is_duplicate
        self.similarity = similarity
        self.matching_record = matching_record
        self.reason = reason
    
    def __str__(self):
        return (f"Duplicate: {self.is_duplicate} | "
                f"Similarity: {self.similarity:.2%} | Reason: {self.reason}")
    
    def to_dict(self):
        return {
            'is_duplicate': self.is_duplicate,
            'similarity': self.similarity,
            'reason': self.reason,
            'matching_record': self.matching_record
        }
