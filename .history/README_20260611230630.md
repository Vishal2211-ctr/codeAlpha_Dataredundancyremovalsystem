"""
Data Validation and Deduplication System - README
Comprehensive system for identifying, classifying, and preventing redundant/false positive data
"""

## System Overview

The Data Validation and Deduplication System is an enterprise-grade solution designed to:

- **Validate** incoming data against defined rules and schemas
- **Detect** duplicates and redundant records using multiple matching strategies
- **Classify** data as unique, redundant, false positive, or suspicious
- **Prevent** duplicate data from being added to cloud databases
- **Maintain** database accuracy and efficiency by removing redundancy
- **Archive** and manage removed data for compliance and auditability

### Key Features

✅ **Multi-Strategy Duplicate Detection**
- Exact hash matching
- Fuzzy matching with configurable similarity thresholds
- Semantic similarity analysis

✅ **Comprehensive Data Validation**
- Field-level validation
- Type checking
- Schema validation
- Null/empty field detection
- Data completeness scoring

✅ **Intelligent Data Classification**
- Redundancy detection
- False positive identification
- Suspicious pattern recognition
- High-confidence scoring

✅ **Cloud Database Integration**
- Abstract database adapter pattern
- Support for Firebase, MongoDB, AWS, Azure
- Batch operations
- Transaction support

✅ **Quality Assurance**
- Database integrity checking
- Data quality assessment
- Automated cleanup operations
- Audit trails and logging

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│        Data Processing Orchestrator                  │
│     (Main coordination and workflow engine)          │
└─────────────────────────────────────────────────────┘
           ↓
    ┌──────┴──────┬───────────┬──────────┐
    ↓             ↓           ↓          ↓
┌─────────┐  ┌──────────┐  ┌────────┐ ┌──────────┐
│ Validator│ │ Duplicate │ │Classifier│ │ Database │
│          │ │ Detector  │ │         │ │ Adapter  │
└─────────┘  └──────────┘  └────────┘ └──────────┘
    ↓             ↓           ↓          ↓
└─────────────────────────────────────────────────────┘
           ↓
    ┌──────┴──────┐
    ↓             ↓
┌─────────┐ ┌──────────┐
│ Utils   │ │ Logger   │
│ (Core)  │ │ (Monitor)│
└─────────┘ └──────────┘
```

---

## Core Components

### 1. DataValidator (`data_validator.py`)
Validates data format and quality before processing.

**Methods:**
- `validate()` - Comprehensive data validation
- `validate_batch()` - Batch validation of multiple records
- `update_config()` - Update validation rules
- `set_required_fields()` - Define mandatory fields
- `set_data_types()` - Define expected types

**Configuration:**
```python
VALIDATION_CONFIG = {
    'required_fields': ['id', 'email'],      # Mandatory fields
    'data_types': {'id': str, 'age': int},   # Type constraints
    'max_string_length': 1000,
    'allow_null': False,
    'strict_mode': True
}
```

### 2. DuplicateDetector (`duplicate_detector.py`)
Identifies duplicate and redundant records using multiple strategies.

**Detection Strategies:**
- **Exact Match** - Hash-based exact comparison (fastest)
- **Fuzzy Match** - Similarity-based matching (configurable threshold)
- **Semantic Similarity** - Meaning-based matching (for text)

**Methods:**
- `check_against_database()` - Check new data against existing records
- `find_internal_duplicates()` - Find duplicates within a dataset
- `deduplicate_list()` - Remove duplicates from a list
- `set_strategies()` - Configure detection strategies
- `set_similarity_threshold()` - Adjust fuzzy matching threshold

**Configuration:**
```python
DUPLICATE_DETECTION = {
    'enabled': True,
    'strategies': ['exact_match', 'semantic_similarity', 'fuzzy_match'],
    'similarity_threshold': 0.85,  # 85% match = duplicate
    'check_fields': None           # None = check all fields
}
```

### 3. DataClassifier (`classifier.py`)
Classifies data into categories: unique, redundant, false positive, suspicious, incomplete.

**Classification Types:**
- `UNIQUE` - Completely new, non-redundant data
- `REDUNDANT` - High similarity to existing records
- `FALSE_POSITIVE` - Doesn't match expected format/reference
- `SUSPICIOUS` - Shows suspicious patterns or anomalies
- `INCOMPLETE` - Missing critical fields (< 50% completeness)

**Methods:**
- `classify()` - Classify a single record
- `classify_batch()` - Classify multiple records
- `get_high_confidence_records()` - Filter by confidence score
- `update_thresholds()` - Adjust classification parameters

**Configuration:**
```python
CLASSIFICATION_CONFIG = {
    'redundancy_threshold': 0.95,        # 95% similarity = redundant
    'false_positive_confidence': 0.7,    # 70% confidence threshold
    'enable_ml_classification': False    # Future ML integration
}
```

### 4. CloudDatabaseAdapter (`database.py`)
Abstraction layer for cloud database operations.

**Supported Databases:**
- Firebase Firestore
- MongoDB Atlas
- AWS DynamoDB
- Azure Cosmos DB
- Custom SQL databases

**Methods:**
- `connect()` / `disconnect()` - Connection management
- `insert()` - Insert single record
- `query()` - Query with filters
- `update()` / `delete()` - Record modifications
- `bulk_insert()` - Batch operations

### 5. DataProcessingOrchestrator (`orchestrator.py`)
Main coordinator that orchestrates the entire workflow.

**Complete Pipeline:**
```
Input Data → Validation → Duplicate Check → Classification → Storage
     ↓          ↓               ↓                  ↓              ↓
   Validate   Pass/Fail    Check DB Record   Classify Type    Insert/Reject
```

**Methods:**
- `process_and_store_data()` - Single record processing
- `batch_process_data()` - Multiple records
- `validate_database_quality()` - Quality assessment
- `cleanup_database()` - Remove duplicates
- `configure_*()` - Configure each component

---

## Usage Examples

### Example 1: Basic Data Validation

```python
from orchestrator import DataProcessingOrchestrator

orchestrator = DataProcessingOrchestrator()

data = {
    'user_id': '12345',
    'email': 'john@example.com',
    'name': 'John Doe',
    'age': 30
}

result = orchestrator.validator.validate(data)
print(f"Valid: {result.is_valid}")
print(f"Message: {result.message}")
```

### Example 2: Duplicate Detection

```python
existing_records = [
    {'user_id': '001', 'email': 'alice@example.com', 'name': 'Alice'},
    {'user_id': '002', 'email': 'bob@example.com', 'name': 'Bob'}
]

new_data = {'user_id': '003', 'email': 'charlie@example.com', 'name': 'Charlie'}

result = orchestrator.duplicate_detector.check_against_database(
    new_data, existing_records
)

print(f"Is Duplicate: {result.is_duplicate}")
print(f"Similarity: {result.similarity:.1%}")
print(f"Reason: {result.reason}")
```

### Example 3: End-to-End Processing

```python
# Connect to database
orchestrator.database.connect()

# Process new record
result = orchestrator.process_and_store_data(
    data={
        'product_id': 'PROD001',
        'name': 'Laptop',
        'price': 999.99
    },
    table='products',
    existing_data=existing_products
)

print(f"Processing successful: {result['success']}")
print(f"Record ID: {result['record_id']}")
print(f"Errors: {result['errors']}")
```

### Example 4: Batch Processing

```python
batch_data = [
    {'id': '1', 'name': 'Product A', 'stock': 100},
    {'id': '2', 'name': 'Product B', 'stock': 50},
    {'id': '1', 'name': 'Product A', 'stock': 100},  # Duplicate
    {'id': '3', 'name': 'Product C'},  # Incomplete
]

summary = orchestrator.batch_process_data(batch_data, 'products')

print(f"Total: {summary['total_records']}")
print(f"Successful: {summary['successful']}")
print(f"Duplicates Found: {summary['duplicates_found']}")
print(f"Invalid Data: {summary['invalid_data']}")
```

### Example 5: Database Quality Assessment

```python
assessment = orchestrator.validate_database_quality('users')

print(f"Integrity Score: {assessment['integrity_check']['integrity_score']:.1%}")
print(f"Duplicates Found: {assessment['integrity_check']['duplicates_found']}")
print(f"Recommendations: {assessment['recommendations']}")
```

### Example 6: Database Cleanup

```python
cleanup_result = orchestrator.cleanup_database('users')

print(f"Duplicates Removed: {cleanup_result['duplicates_removed']}")
print(f"Status: {cleanup_result['status']}")
```

---

## Configuration

### Validation Configuration
```python
VALIDATION_CONFIG = {
    'required_fields': ['id', 'email'],
    'data_types': {'id': str, 'email': str, 'age': int},
    'max_string_length': 1000,
    'allow_null': False,
    'strict_mode': True
}
```

### Duplicate Detection Configuration
```python
DUPLICATE_DETECTION = {
    'enabled': True,
    'strategies': ['exact_match', 'semantic_similarity', 'fuzzy_match'],
    'similarity_threshold': 0.85,
    'check_fields': None  # None = all fields
}
```

### Classification Configuration
```python
CLASSIFICATION_CONFIG = {
    'redundancy_threshold': 0.95,
    'false_positive_confidence': 0.7,
    'enable_ml_classification': False
}
```

### Database Configuration
```python
DATABASE_CONFIG = {
    'type': 'firebase',  # or 'mongodb', 'dynamodb', etc.
    'connection_string': 'your_connection_string',
    'timeout': 30,
    'retry_attempts': 3
}
```

---

## Data Classification Logic

### Redundancy Detection
- Calculates field similarity between new and existing data
- If similarity ≥ `redundancy_threshold` (default 95%), marks as redundant
- Returns matching records for reference

### False Positive Detection
- Compares data against reference schema
- Checks for missing required fields
- Identifies unexpected fields
- Accumulates confidence score
- If ≥ `false_positive_confidence` threshold, marks as false positive

### Suspicious Pattern Detection
- Detects repetitive values
- Identifies unusually long strings
- Finds high special character ratios
- Flags anomalous patterns

---

## Error Handling

The system provides comprehensive error handling:

```python
result = orchestrator.process_and_store_data(data, 'table')

if result['success']:
    print(f"Data stored with ID: {result['record_id']}")
else:
    for error in result['errors']:
        print(f"Error: {error}")
    
    # Check specific issues
    if result['validation']:
        print(f"Validation errors: {result['validation']['errors']}")
```

---

## Logging

The system uses comprehensive logging at every stage:

```python
from logger import get_logger

logger = get_logger()
logger.info("Processing started")
logger.warning("Duplicate found")
logger.error("Database connection failed")
```

Logs are written to:
- Console output (configurable)
- `data_validation.log` file
- Includes timestamps and operation details

---

## Performance Optimization

### Batch Processing
Process multiple records efficiently:
```python
summary = orchestrator.batch_process_data(large_dataset, 'table')
```

### Caching
In-memory caching of existing records during batch operations prevents repeated database queries.

### Indexing
Define index fields in database for faster duplicate detection:
```python
DUPLICATE_DETECTION = {
    'check_fields': ['email', 'phone']  # Index these fields
}
```

---

## Testing

Run comprehensive test suite:

```bash
python test_system.py
```

Tests cover:
- Data validation
- Duplicate detection
- Classification logic
- Database operations
- Batch processing
- Error handling

---

## Best Practices

1. **Always validate before processing**
   ```python
   validation = orchestrator.validator.validate(data)
   if validation.is_valid:
       # Process data
   ```

2. **Use appropriate similarity thresholds**
   - 0.95 for strict duplicate detection
   - 0.85 for fuzzy matching
   - 0.70 for semantic similarity

3. **Batch process for efficiency**
   ```python
   orchestrator.batch_process_data(large_list, 'table')
   ```

4. **Monitor database quality**
   ```python
   orchestrator.validate_database_quality('table')
   ```

5. **Log all operations**
   - Configure logging level appropriately
   - Archive logs for audit trails

6. **Handle errors gracefully**
   - Check result['errors'] after processing
   - Implement retry logic for failures

---

## Integration Examples

### Firebase Integration
```python
from database import CloudDatabaseAdapter
db = CloudDatabaseAdapter({
    'type': 'firebase',
    'connection_string': 'your_firebase_project_id'
})
```

### MongoDB Integration
```python
db = CloudDatabaseAdapter({
    'type': 'mongodb',
    'connection_string': 'mongodb+srv://user:pass@cluster.mongodb.net/db'
})
```

### Custom Integration
Extend `Database` abstract class for custom implementations.

---

## Troubleshooting

### High False Positive Rate
- Reduce `false_positive_confidence` threshold
- Review reference schema
- Check for data quality issues

### Missing Duplicates
- Lower `similarity_threshold`
- Add more detection strategies
- Check `check_fields` configuration

### Performance Issues
- Use batch processing
- Reduce similarity threshold check
- Configure database indexes
- Archive old data

---

## Support & Contributions

For issues, feature requests, or contributions:
- Review existing examples
- Check test cases
- Consult configuration options
- Enable debug logging

---

## License

This system is designed for enterprise data validation and quality assurance.

---

**Version:** 1.0.0
**Last Updated:** 2024
**Status:** Production Ready
"""
