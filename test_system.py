"""
Unit Tests for Data Validation and Deduplication System
"""
import unittest
from utils import DataUtils, ValidationResult, DuplicateResult
from data_validator import DataValidator, SchemaValidator
from duplicate_detector import DuplicateDetector
from classifier import DataClassifier, DataClassification
from orchestrator import DataProcessingOrchestrator


class TestDataUtils(unittest.TestCase):
    """Test utility functions"""
    
    def test_normalize_data(self):
        """Test data normalization"""
        data = {
            'name': '  John Doe  ',
            'email': 'JOHN@EXAMPLE.COM',
            'tags': ['C', 'A', 'B']
        }
        
        normalized = DataUtils.normalize_data(data)
        
        self.assertEqual(normalized['name'], 'john doe')
        self.assertEqual(normalized['email'], 'john@example.com')
        self.assertEqual(normalized['tags'], ['a', 'b', 'c'])
    
    def test_generate_hash(self):
        """Test hash generation"""
        data1 = {'id': 1, 'name': 'John'}
        data2 = {'id': 1, 'name': 'John'}
        data3 = {'id': 2, 'name': 'Jane'}
        
        hash1 = DataUtils.generate_hash(data1)
        hash2 = DataUtils.generate_hash(data2)
        hash3 = DataUtils.generate_hash(data3)
        
        self.assertEqual(hash1, hash2)
        self.assertNotEqual(hash1, hash3)
    
    def test_calculate_similarity(self):
        """Test string similarity calculation"""
        sim1 = DataUtils.calculate_similarity("hello", "hello")
        sim2 = DataUtils.calculate_similarity("hello", "hallo")
        sim3 = DataUtils.calculate_similarity("hello", "world")
        
        self.assertEqual(sim1, 1.0)
        self.assertGreater(sim2, 0.7)
        self.assertLess(sim3, 0.5)
    
    def test_calculate_field_similarity(self):
        """Test field-level similarity"""
        data1 = {'name': 'John Doe', 'email': 'john@example.com'}
        data2 = {'name': 'John Doe', 'email': 'john@example.com'}
        data3 = {'name': 'Jane Doe', 'email': 'jane@example.com'}
        
        sim1 = DataUtils.calculate_field_similarity(data1, data2)
        sim2 = DataUtils.calculate_field_similarity(data1, data3)
        
        self.assertEqual(sim1, 1.0)
        self.assertLess(sim2, sim1)
    
    def test_detect_null_or_empty(self):
        """Test null/empty field detection"""
        data = {
            'name': 'John',
            'email': '',
            'phone': None,
            'age': 0
        }
        
        empty_fields = DataUtils.detect_null_or_empty(data)
        
        self.assertIn('email', empty_fields)
        self.assertIn('phone', empty_fields)
    
    def test_validate_data_types(self):
        """Test data type validation"""
        data = {'name': 'John', 'age': 30, 'active': True}
        expected_types = {'name': str, 'age': int, 'active': bool}
        
        is_valid, errors = DataUtils.validate_data_types(data, expected_types)
        
        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)
    
    def test_calculate_completeness(self):
        """Test data completeness calculation"""
        data_complete = {'name': 'John', 'email': 'john@example.com'}
        data_incomplete = {'name': 'John', 'email': None}
        data_empty = {}
        
        comp1 = DataUtils.calculate_completeness(data_complete)
        comp2 = DataUtils.calculate_completeness(data_incomplete)
        comp3 = DataUtils.calculate_completeness(data_empty)
        
        self.assertEqual(comp1, 1.0)
        self.assertEqual(comp2, 0.5)
        self.assertEqual(comp3, 0.0)


class TestDataValidator(unittest.TestCase):
    """Test data validation"""
    
    def setUp(self):
        self.validator = DataValidator()
    
    def test_validate_valid_data(self):
        """Test validation of valid data"""
        data = {'id': '1', 'name': 'John', 'email': 'john@example.com'}
        result = self.validator.validate(data)
        
        self.assertTrue(result.is_valid)
    
    def test_validate_empty_data(self):
        """Test validation of empty data"""
        result = self.validator.validate({})
        
        self.assertFalse(result.is_valid)
    
    def test_validate_none_data(self):
        """Test validation of None data"""
        result = self.validator.validate(None)
        
        self.assertFalse(result.is_valid)
    
    def test_batch_validation(self):
        """Test batch validation"""
        data_list = [
            {'id': '1', 'name': 'John'},
            {'id': '2', 'name': 'Jane'},
            {}  # Invalid
        ]
        
        results = self.validator.validate_batch(data_list)
        
        self.assertEqual(len(results), 3)
        self.assertTrue(results[0].is_valid)
        self.assertTrue(results[1].is_valid)
        self.assertFalse(results[2].is_valid)


class TestSchemaValidator(unittest.TestCase):
    """Test schema validation"""
    
    def setUp(self):
        self.schema_validator = SchemaValidator()
    
    def test_schema_validation_valid(self):
        """Test schema validation with valid data"""
        schema = {
            'name': {'type': str, 'required': True, 'min_length': 1},
            'age': {'type': int, 'required': False}
        }
        data = {'name': 'John', 'age': 30}
        
        result = self.schema_validator.validate_schema(data, schema)
        
        self.assertTrue(result.is_valid)
    
    def test_schema_validation_missing_required(self):
        """Test schema validation with missing required field"""
        schema = {
            'name': {'type': str, 'required': True}
        }
        data = {'age': 30}
        
        result = self.schema_validator.validate_schema(data, schema)
        
        self.assertFalse(result.is_valid)


class TestDuplicateDetector(unittest.TestCase):
    """Test duplicate detection"""
    
    def setUp(self):
        self.detector = DuplicateDetector()
    
    def test_exact_match_detection(self):
        """Test exact duplicate detection"""
        existing = [
            {'id': '1', 'name': 'John', 'email': 'john@example.com'}
        ]
        new_data = {'id': '1', 'name': 'John', 'email': 'john@example.com'}
        
        result = self.detector.check_against_database(new_data, existing)
        
        self.assertTrue(result.is_duplicate)
        self.assertEqual(result.similarity, 1.0)
    
    def test_no_duplicate(self):
        \"\"\"Test when data is unique\"\"\"
        existing = [
            {'id': '1', 'name': 'John', 'email': 'john@example.com'}
        ]
        new_data = {'id': '2', 'name': 'Jane', 'email': 'jane@example.com'}
        
        result = self.detector.check_against_database(new_data, existing)
        
        self.assertFalse(result.is_duplicate)
    
    def test_fuzzy_match_detection(self):
        \"\"\"Test fuzzy match detection\"\"\"
        existing = [
            {'id': '1', 'name': 'John Doe', 'email': 'john@example.com'}
        ]
        new_data = {'id': '1', 'name': 'John D.', 'email': 'john@example.com'}
        
        result = self.detector.check_against_database(new_data, existing)
        
        # Should detect as similar (depending on threshold)
        self.assertGreater(result.similarity, 0.8)
    
    def test_deduplicate_list(self):
        \"\"\"Test list deduplication\"\"\"
        data_list = [
            {'id': '1', 'name': 'John'},
            {'id': '2', 'name': 'Jane'},
            {'id': '1', 'name': 'John'}  # Duplicate
        ]
        
        unique = self.detector.deduplicate_list(data_list)
        
        self.assertEqual(len(unique), 2)
    
    def test_find_internal_duplicates(self):
        \"\"\"Test finding duplicates within a list\"\"\"
        data_list = [
            {'id': '1', 'name': 'John'},
            {'id': '2', 'name': 'Jane'},
            {'id': '1', 'name': 'John'}
        ]
        
        duplicates = self.detector.find_internal_duplicates(data_list)
        
        self.assertGreater(len(duplicates), 0)


class TestDataClassifier(unittest.TestCase):
    \"\"\"Test data classification\"\"\"
    
    def setUp(self):
        self.classifier = DataClassifier()
    
    def test_classify_unique_data(self):
        \"\"\"Test classification of unique data\"\"\"
        data = {'id': '1', 'name': 'John', 'email': 'john@example.com'}
        existing = [{'id': '2', 'name': 'Jane', 'email': 'jane@example.com'}]
        
        result = self.classifier.classify(data, existing)
        
        self.assertEqual(result['classification'], DataClassification.UNIQUE.value)
    
    def test_classify_redundant_data(self):
        \"\"\"Test classification of redundant data\"\"\"
        data = {'id': '1', 'name': 'John Doe', 'email': 'john@example.com'}
        existing = [{'id': '1', 'name': 'John Doe', 'email': 'john@example.com'}]
        
        result = self.classifier.classify(data, existing)
        
        self.assertEqual(result['classification'], DataClassification.REDUNDANT.value)
    
    def test_classify_incomplete_data(self):
        \"\"\"Test classification of incomplete data\"\"\"
        data = {'id': '1'}  # Missing most fields
        
        result = self.classifier.classify(data)
        
        self.assertEqual(result['classification'], DataClassification.INCOMPLETE.value)
    
    def test_classify_batch(self):
        \"\"\"Test batch classification\"\"\"
        data_list = [
            {'id': '1', 'name': 'John', 'email': 'john@example.com'},
            {'id': '2'},  # Incomplete
            {'id': '1', 'name': 'John', 'email': 'john@example.com'}  # Redundant
        ]
        existing = [{'id': '1', 'name': 'John', 'email': 'john@example.com'}]
        
        results = self.classifier.classify_batch(data_list, existing)
        
        self.assertEqual(len(results), 3)


class TestOrchestrator(unittest.TestCase):
    \"\"\"Test the main orchestrator\"\"\"
    
    def setUp(self):
        self.orchestrator = DataProcessingOrchestrator()
        self.orchestrator.database.is_connected = True
    
    def test_process_valid_unique_data(self):
        \"\"\"Test processing valid unique data\"\"\"
        data = {'id': '1', 'name': 'John', 'email': 'john@example.com'}
        existing = []
        
        result = self.orchestrator.process_and_store_data(
            data, 'test_table', existing_data=existing
        )
        
        self.assertIn('validation', result)
        self.assertIn('duplicate_check', result)
        self.assertIn('classification', result)
    
    def test_get_system_status(self):
        \"\"\"Test getting system status\"\"\"
        status = self.orchestrator.get_system_status()
        
        self.assertIn('database_connected', status)
        self.assertIn('components', status)
        self.assertIn('configuration', status)


def run_tests():
    \"\"\"Run all tests\"\"\"
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == '__main__':
    run_tests()
