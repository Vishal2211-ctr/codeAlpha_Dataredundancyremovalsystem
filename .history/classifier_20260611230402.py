"""
Data Classification Module - Classifies data as redundant or false positive
"""
from typing import Dict, List, Optional
from enum import Enum
from utils import DataUtils
from logger import get_logger
from config import CLASSIFICATION_CONFIG


class DataClassification(Enum):
    """Enumeration of data classifications"""
    UNIQUE = "unique"
    REDUNDANT = "redundant"
    FALSE_POSITIVE = "false_positive"
    SUSPICIOUS = "suspicious"
    INCOMPLETE = "incomplete"


class DataClassifier:
    """Classifies data records based on various criteria"""
    
    def __init__(self, config: Dict = None):
        self.config = config or CLASSIFICATION_CONFIG
        self.logger = get_logger()
        self.redundancy_threshold = self.config.get('redundancy_threshold', 0.95)
        self.false_positive_confidence = self.config.get('false_positive_confidence', 0.7)
    
    def classify(self, data: Dict, existing_data: List[Dict] = None,
                 reference_data: Dict = None) -> Dict:
        """
        Classify a data record
        
        Args:
            data: Data record to classify
            existing_data: List of existing records for comparison
            reference_data: Reference data for validation
        
        Returns:
            Dictionary with classification, confidence, and details
        """
        classification = DataClassification.UNIQUE
        confidence = 1.0
        details = {}
        
        # Check for incomplete data
        completeness = DataUtils.calculate_completeness(data)
        if completeness < 0.5:
            classification = DataClassification.INCOMPLETE
            confidence = 1.0 - completeness
            details['completeness'] = completeness
            return self._format_result(classification, confidence, details)
        
        if existing_data:
            # Check for redundancy
            redundancy_result = self._check_redundancy(data, existing_data)
            if redundancy_result['is_redundant']:
                classification = DataClassification.REDUNDANT
                confidence = redundancy_result['confidence']
                details.update(redundancy_result)
                return self._format_result(classification, confidence, details)
            
            details['redundancy_check'] = redundancy_result
        
        # Check for false positives
        if reference_data:
            false_positive_result = self._check_false_positive(data, reference_data)
            if false_positive_result['is_false_positive']:
                classification = DataClassification.FALSE_POSITIVE
                confidence = false_positive_result['confidence']
                details.update(false_positive_result)
                return self._format_result(classification, confidence, details)
            
            details['false_positive_check'] = false_positive_result
        
        # Check for suspicious patterns
        suspicious_result = self._check_suspicious_patterns(data)
        if suspicious_result['is_suspicious']:
            classification = DataClassification.SUSPICIOUS
            confidence = suspicious_result['confidence']
            details.update(suspicious_result)
        
        return self._format_result(classification, confidence, details)
    
    def _check_redundancy(self, data: Dict, existing_data: List[Dict]) -> Dict:
        """
        Check if data is redundant (highly similar to existing records)
        """
        if not existing_data:
            return {'is_redundant': False, 'confidence': 0.0, 'matches': []}
        
        matches = []
        max_similarity = 0.0
        
        for existing in existing_data:
            similarity = DataUtils.calculate_field_similarity(data, existing)
            
            if similarity > max_similarity:
                max_similarity = similarity
            
            if similarity >= self.redundancy_threshold:
                matches.append({
                    'similarity': similarity,
                    'record': existing
                })
        
        is_redundant = len(matches) > 0
        confidence = max_similarity if is_redundant else 0.0
        
        return {
            'is_redundant': is_redundant,
            'confidence': confidence,
            'max_similarity': max_similarity,
            'matches': matches,
            'threshold': self.redundancy_threshold
        }
    
    def _check_false_positive(self, data: Dict, reference_data: Dict) -> Dict:
        """
        Check if data is a false positive (doesn't match expected reference)
        """
        confidence = 0.0
        issues = []
        
        # Check for required fields from reference
        for key, expected_type in reference_data.items():
            if key not in data:
                issues.append(f"Missing expected field: {key}")
                confidence += 0.1
            elif not isinstance(data[key], expected_type):
                issues.append(
                    f"Field '{key}' type mismatch: "
                    f"got {type(data[key]).__name__}, expected {expected_type.__name__}"
                )
                confidence += 0.15
        
        # Check for unexpected fields that shouldn't exist
        for key in data:
            if key not in reference_data:
                issues.append(f"Unexpected field found: {key}")
                confidence += 0.05
        
        is_false_positive = confidence >= self.false_positive_confidence
        
        return {
            'is_false_positive': is_false_positive,
            'confidence': min(confidence, 1.0),
            'issues': issues
        }
    
    def _check_suspicious_patterns(self, data: Dict) -> Dict:
        """
        Check for suspicious patterns in data
        """
        suspicious_indicators = []
        confidence = 0.0
        
        # Check for repetitive values
        string_values = [str(v).lower() for v in data.values() if isinstance(v, str)]
        if string_values:
            if len(set(string_values)) < len(string_values) * 0.3:
                suspicious_indicators.append("Repetitive values detected")
                confidence += 0.2
        
        # Check for extremely long strings
        for key, value in data.items():
            if isinstance(value, str) and len(value) > 5000:
                suspicious_indicators.append(f"Field '{key}' has unusually long value")
                confidence += 0.15
        
        # Check for unusual patterns (numbers, special chars)
        for key, value in data.items():
            if isinstance(value, str):
                special_char_ratio = sum(1 for c in value if not c.isalnum() and c != ' ') / max(len(value), 1)
                if special_char_ratio > 0.5:
                    suspicious_indicators.append(f"Field '{key}' has high special character ratio")
                    confidence += 0.1
        
        return {
            'is_suspicious': confidence > 0.3,
            'confidence': min(confidence, 1.0),
            'indicators': suspicious_indicators
        }
    
    def classify_batch(self, data_list: List[Dict], existing_data: List[Dict] = None,
                      reference_data: Dict = None) -> List[Dict]:
        """
        Classify a batch of data records
        """
        results = []
        
        for idx, data in enumerate(data_list):
            result = self.classify(data, existing_data, reference_data)
            result['record_index'] = idx
            results.append(result)
        
        # Summary
        classifications = {}
        for result in results:
            classification_type = result['classification']
            classifications[classification_type] = classifications.get(classification_type, 0) + 1
        
        self.logger.info(f"Batch classification summary: {classifications}")
        
        return results
    
    def _format_result(self, classification: DataClassification, confidence: float,
                       details: Dict) -> Dict:
        """Format classification result"""
        return {
            'classification': classification.value,
            'confidence': min(max(confidence, 0.0), 1.0),
            'details': details
        }
    
    def get_high_confidence_records(self, classification_results: List[Dict],
                                    min_confidence: float = 0.8,
                                    classification_type: Optional[str] = None) -> List[Dict]:
        """
        Filter classification results by confidence and type
        """
        filtered = []
        
        for result in classification_results:
            if result['confidence'] >= min_confidence:
                if classification_type is None or result['classification'] == classification_type:
                    filtered.append(result)
        
        return filtered
    
    def update_thresholds(self, redundancy_threshold: float = None,
                         false_positive_confidence: float = None):
        """Update classification thresholds"""
        if redundancy_threshold is not None and 0 <= redundancy_threshold <= 1:
            self.redundancy_threshold = redundancy_threshold
            self.logger.info(f"Redundancy threshold updated to {redundancy_threshold:.2%}")
        
        if false_positive_confidence is not None and 0 <= false_positive_confidence <= 1:
            self.false_positive_confidence = false_positive_confidence
            self.logger.info(f"False positive confidence threshold updated to {false_positive_confidence:.2%}")
