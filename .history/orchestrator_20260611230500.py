"""
Data Validation and Deduplication Orchestrator - Main system coordinator
"""
from typing import Dict, List, Tuple, Optional
from data_validator import DataValidator, SchemaValidator
from duplicate_detector import DuplicateDetector
from classifier import DataClassifier, DataClassification
from database import CloudDatabaseAdapter, DataRepository
from logger import get_logger
from config import (
    VALIDATION_CONFIG, DUPLICATE_DETECTION, 
    CLASSIFICATION_CONFIG, DATABASE_CONFIG
)


class DataProcessingOrchestrator:
    """
    Main orchestrator that coordinates validation, deduplication,
    classification, and database operations
    """
    
    def __init__(self):
        self.logger = get_logger()
        
        # Initialize components
        self.validator = DataValidator(VALIDATION_CONFIG)
        self.schema_validator = SchemaValidator()
        self.duplicate_detector = DuplicateDetector(DUPLICATE_DETECTION)
        self.classifier = DataClassifier(CLASSIFICATION_CONFIG)
        self.database = CloudDatabaseAdapter(DATABASE_CONFIG)
        self.repository = DataRepository(self.database)
        
        self.logger.info("Data Processing Orchestrator initialized")
    
    def process_and_store_data(self, data: Dict, table: str,
                               schema: Dict = None,
                               existing_data: List[Dict] = None) -> Dict:
        """
        Complete data processing pipeline:
        1. Validate data format
        2. Check for duplicates
        3. Classify data
        4. Store if valid and unique
        
        Args:
            data: New data record
            table: Database table name
            schema: Optional schema for validation
            existing_data: Existing records for duplicate check
        
        Returns:
            Processing result with status and details
        """
        result = {
            'success': False,
            'record_id': None,
            'validation': None,
            'duplicate_check': None,
            'classification': None,
            'database_operation': None,
            'errors': []
        }
        
        try:
            # Step 1: Validate data format
            self.logger.info("Step 1: Validating data format")
            validation_result = self.validator.validate(data)
            result['validation'] = validation_result.to_dict()
            
            if not validation_result.is_valid:
                result['errors'].append(f"Validation failed: {validation_result.message}")
                self.logger.warning(f"Data validation failed: {validation_result.message}")
                return result
            
            # Step 2: Optional schema validation
            if schema:
                self.logger.info("Step 2: Validating against schema")
                schema_result = self.schema_validator.validate_schema(data, schema)
                if not schema_result.is_valid:
                    result['errors'].append(f"Schema validation failed: {schema_result.message}")
                    return result
            
            # Step 3: Check for duplicates
            self.logger.info("Step 3: Checking for duplicates")
            if existing_data:
                dup_result = self.duplicate_detector.check_against_database(
                    data, existing_data
                )
                result['duplicate_check'] = dup_result.to_dict()
                
                if dup_result.is_duplicate:
                    result['errors'].append(
                        f"Duplicate found (Similarity: {dup_result.similarity:.1%})"
                    )
                    self.logger.warning(f"Duplicate detected: {dup_result.reason}")
                    return result
            
            # Step 4: Classify data
            self.logger.info("Step 4: Classifying data")
            classification = self.classifier.classify(data, existing_data)
            result['classification'] = classification
            
            # Check classification result
            if classification['classification'] in [
                DataClassification.FALSE_POSITIVE.value,
                DataClassification.INCOMPLETE.value
            ] and classification['confidence'] > 0.7:
                result['errors'].append(
                    f"Data classified as {classification['classification']} "
                    f"(Confidence: {classification['confidence']:.1%})"
                )
                self.logger.warning(
                    f"Data classified as suspicious: {classification['classification']}"
                )
                return result
            
            # Step 5: Store in database
            self.logger.info("Step 5: Storing data in database")
            success, message = self.repository.save_unique_data(
                table, data, existing_data or [], self.duplicate_detector
            )
            result['database_operation'] = {'success': success, 'message': message}
            
            if success:
                result['success'] = True
                self.logger.info(f"Data successfully processed and stored: {message}")
            else:
                result['errors'].append(f"Database operation failed: {message}")
        
        except Exception as e:
            result['errors'].append(f"Unexpected error: {str(e)}")
            self.logger.error(f"Processing pipeline error: {str(e)}")
        
        return result
    
    def batch_process_data(self, data_list: List[Dict], table: str,
                           schema: Dict = None) -> Dict:
        """
        Process multiple data records in batch
        
        Returns:
            Batch processing summary
        """
        summary = {
            'total_records': len(data_list),
            'processed': 0,
            'successful': 0,
            'failed': 0,
            'duplicates_found': 0,
            'invalid_data': 0,
            'details': []
        }
        
        self.logger.info(f"Starting batch processing of {len(data_list)} records")
        
        # Get all existing data first
        existing_data = self.database.get_all_records(table)
        
        for idx, data in enumerate(data_list):
            self.logger.info(f"Processing record {idx + 1}/{len(data_list)}")
            
            result = self.process_and_store_data(data, table, schema, existing_data)
            summary['processed'] += 1
            
            if result['success']:
                summary['successful'] += 1
                existing_data.append(data)  # Add to in-memory list
            else:
                summary['failed'] += 1
                
                # Count specific issues
                errors = result.get('errors', [])
                if any('duplicate' in e.lower() for e in errors):
                    summary['duplicates_found'] += 1
                elif any('validation' in e.lower() for e in errors):
                    summary['invalid_data'] += 1
            
            summary['details'].append({
                'record_index': idx,
                'success': result['success'],
                'errors': result.get('errors', [])
            })
        
        self.logger.info(f"Batch processing complete: {summary['successful']}/{summary['total_records']} successful")
        return summary
    
    def validate_database_quality(self, table: str) -> Dict:
        """
        Assess database quality and identify issues
        
        Returns:
            Quality assessment results
        """
        self.logger.info(f"Validating database quality for table: {table}")
        
        integrity = self.repository.validator.check_data_integrity(table)
        
        assessment = {
            'table': table,
            'integrity_check': integrity,
            'recommendations': []
        }
        
        if integrity.get('duplicates_found', 0) > 0:
            assessment['recommendations'].append(
                f"Found {integrity['duplicates_found']} duplicates. "
                f"Consider running cleanup_duplicates()"
            )
        
        if integrity.get('integrity_score', 1.0) < 0.95:
            assessment['recommendations'].append(
                f"Integrity score is low ({integrity['integrity_score']:.1%}). "
                f"Data quality needs improvement."
            )
        
        return assessment
    
    def cleanup_database(self, table: str) -> Dict:
        """
        Remove duplicates and optimize database
        
        Returns:
            Cleanup results
        """
        self.logger.info(f"Starting database cleanup for table: {table}")
        
        removed = self.repository.cleanup_duplicates(table)
        
        quality_after = self.validate_database_quality(table)
        
        return {
            'table': table,
            'duplicates_removed': removed,
            'quality_after_cleanup': quality_after,
            'status': 'completed'
        }
    
    def configure_validation(self, config: Dict):
        """Update validation configuration"""
        self.validator.update_config(config)
        self.logger.info("Validation configuration updated")
    
    def configure_deduplication(self, config: Dict):
        """Update deduplication configuration"""
        self.duplicate_detector.set_strategies(config.get('strategies', []))
        threshold = config.get('similarity_threshold')
        if threshold:
            self.duplicate_detector.set_similarity_threshold(threshold)
        self.logger.info("Deduplication configuration updated")
    
    def configure_classification(self, config: Dict):
        """Update classification configuration"""
        self.classifier.update_thresholds(
            config.get('redundancy_threshold'),
            config.get('false_positive_confidence')
        )
        self.logger.info("Classification configuration updated")
    
    def get_system_status(self) -> Dict:
        """Get current system status"""
        return {
            'database_connected': self.database.is_connected,
            'components': {
                'validator': 'initialized',
                'duplicate_detector': 'initialized',
                'classifier': 'initialized',
                'database': 'connected' if self.database.is_connected else 'disconnected'
            },
            'configuration': {
                'validation': VALIDATION_CONFIG,
                'duplicate_detection': DUPLICATE_DETECTION,
                'classification': CLASSIFICATION_CONFIG
            }
        }
