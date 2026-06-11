"""
Configuration settings for the Data Validation and Deduplication System
"""

# Database Configuration
DATABASE_CONFIG = {
    'type': 'cloud',  # 'cloud', 'local', 'firebase', 'mongodb'
    'connection_string': 'your_cloud_db_connection_string',
    'timeout': 30,
    'retry_attempts': 3,
}

# Duplicate Detection Configuration
DUPLICATE_DETECTION = {
    'enabled': True,
    'strategies': ['exact_match', 'semantic_similarity', 'fuzzy_match'],
    'similarity_threshold': 0.85,  # For semantic and fuzzy matching
    'check_fields': None,  # None means check all fields; or specify ['field1', 'field2']
}

# Data Validation Configuration
VALIDATION_CONFIG = {
    'required_fields': [],  # Define required fields for your data
    'data_types': {},  # Define expected data types
    'max_string_length': 1000,
    'allow_null': False,
    'strict_mode': True,
}

# Classification Configuration
CLASSIFICATION_CONFIG = {
    'redundancy_threshold': 0.95,  # Similarity threshold for redundancy
    'false_positive_confidence': 0.7,
    'enable_ml_classification': False,  # Use ML model for classification
}

# Logging Configuration
LOGGING_CONFIG = {
    'level': 'INFO',  # 'DEBUG', 'INFO', 'WARNING', 'ERROR'
    'log_file': 'data_validation.log',
    'console_output': True,
}

# Data Retention Configuration
DATA_RETENTION = {
    'keep_redundant_entries': False,  # Remove or keep redundant entries
    'archive_removed_data': True,
    'retention_days': 90,
}
