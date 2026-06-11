# API Reference

Complete API documentation for the Data Validation and Deduplication System.

## Table of Contents
1. [DataValidator](#datavalidator)
2. [SchemaValidator](#schemavalidator)
3. [DuplicateDetector](#duplicatedetector)
4. [DataClassifier](#dataclassifier)
5. [CloudDatabaseAdapter](#clouddatabaseadapter)
6. [DataRepository](#datarepository)
7. [DataProcessingOrchestrator](#dataprocessingorchestrator)
8. [Utility Classes](#utility-classes)

---

## DataValidator

### Class: `DataValidator`

Main validation engine for data format and quality checks.

#### Constructor
```python
DataValidator(config: Dict = None)
```

#### Methods

### `validate(data: Dict, strict: bool = None) -> ValidationResult`
Perform comprehensive validation on data.

**Parameters:**
- `data` (Dict): Data dictionary to validate
- `strict` (bool, optional): Override strict_mode from config

**Returns:**
- `ValidationResult`: Object with validation status

**Example:**
```python
validator = DataValidator()
result = validator.validate({'id': '1', 'name': 'John'})
print(f"Valid: {result.is_valid}")
print(f"Message: {result.message}")
print(f"Errors: {result.details['errors']}")
```

---

### `validate_batch(data_list: List[Dict]) -> List[ValidationResult]`
Validate multiple records.

**Parameters:**
- `data_list` (List[Dict]): List of data dictionaries

**Returns:**
- `List[ValidationResult]`: Results for each record

**Example:**
```python
results = validator.validate_batch([
    {'id': '1', 'name': 'John'},
    {'id': '2', 'name': 'Jane'},
    {}  # Invalid
])
```

---

### `update_config(new_config: Dict)`
Update validation configuration.

**Parameters:**
- `new_config` (Dict): New configuration to merge

**Example:**
```python
validator.update_config({
    'required_fields': ['id', 'email'],
    'strict_mode': True
})
```

---

### `set_required_fields(fields: List[str])`
Set the list of required fields.

**Parameters:**
- `fields` (List[str]): Field names that are required

**Example:**
```python
validator.set_required_fields(['user_id', 'email', 'password'])
```

---

### `set_data_types(types_dict: Dict[str, type])`
Set expected data types.

**Parameters:**
- `types_dict` (Dict[str, type]): Field name to type mapping

**Example:**
```python
validator.set_data_types({
    'user_id': str,
    'age': int,
    'active': bool,
    'tags': list
})
```

---

## SchemaValidator

### Class: `SchemaValidator`

Schema-based validation for complex data structures.

#### Methods

### `validate_schema(data: Dict, schema: Dict) -> ValidationResult`
Validate data against a defined schema.

**Parameters:**
- `data` (Dict): Data to validate
- `schema` (Dict): Schema definition

**Schema Format:**
```python
schema = {
    'field_name': {
        'type': str,           # Required type
        'required': True,      # Is required
        'min_length': 1,       # Min string length
        'max_length': 100,     # Max string length
        'pattern': regex_str   # Optional regex pattern
    }
}
```

**Returns:**
- `ValidationResult`: Validation result

**Example:**
```python
schema = {
    'email': {
        'type': str,
        'required': True,
        'min_length': 5,
        'max_length': 255
    },
    'age': {
        'type': int,
        'required': False
    }
}

result = schema_validator.validate_schema(data, schema)
```

---

## DuplicateDetector

### Class: `DuplicateDetector`

Advanced duplicate detection with multiple strategies.

#### Constructor
```python
DuplicateDetector(config: Dict = None)
```

#### Methods

### `check_against_database(new_data: Dict, existing_data: List[Dict], key_fields: Optional[List[str]] = None) -> DuplicateResult`
Check if new data is duplicate against existing records.

**Parameters:**
- `new_data` (Dict): New data record
- `existing_data` (List[Dict]): Existing records in database
- `key_fields` (List[str], optional): Fields to prioritize

**Returns:**
- `DuplicateResult`: Detection result with similarity

**Example:**
```python
detector = DuplicateDetector()
existing = [
    {'id': '1', 'email': 'user1@example.com', 'name': 'User One'}
]
new_data = {'id': '2', 'email': 'user2@example.com', 'name': 'User Two'}

result = detector.check_against_database(new_data, existing)
print(f"Is Duplicate: {result.is_duplicate}")
print(f"Similarity: {result.similarity:.1%}")
print(f"Reason: {result.reason}")
```

---

### `find_internal_duplicates(data_list: List[Dict]) -> List[Tuple[int, int, float]]`
Find duplicate pairs within a dataset.

**Parameters:**
- `data_list` (List[Dict]): List of records

**Returns:**
- `List[Tuple[int, int, float]]`: List of (index1, index2, similarity)

**Example:**
```python
data = [
    {'id': '1', 'name': 'John'},
    {'id': '2', 'name': 'Jane'},
    {'id': '1', 'name': 'John'}  # Duplicate of first
]

duplicates = detector.find_internal_duplicates(data)
for idx1, idx2, sim in duplicates:
    print(f"Duplicates: records {idx1} and {idx2} ({sim:.1%})")
```

---

### `deduplicate_list(data_list: List[Dict], keep_first: bool = True) -> List[Dict]`
Remove duplicates from a list.

**Parameters:**
- `data_list` (List[Dict]): List with duplicates
- `keep_first` (bool): Keep first or last occurrence

**Returns:**
- `List[Dict]`: Deduplicated list

**Example:**
```python
original = [
    {'id': '1', 'name': 'John'},
    {'id': '2', 'name': 'Jane'},
    {'id': '1', 'name': 'John'}  # Duplicate
]

unique = detector.deduplicate_list(original)
# Result: 2 records
```

---

### `set_strategies(strategies: List[str])`
Update duplicate detection strategies.

**Parameters:**
- `strategies` (List[str]): List of strategies to use
  - `'exact_match'` - Hash-based comparison
  - `'fuzzy_match'` - Similarity-based
  - `'semantic_similarity'` - Meaning-based

**Example:**
```python
detector.set_strategies(['exact_match', 'fuzzy_match'])
```

---

### `set_similarity_threshold(threshold: float)`
Update similarity threshold for fuzzy matching.

**Parameters:**
- `threshold` (float): Threshold between 0.0 and 1.0

**Example:**
```python
detector.set_similarity_threshold(0.80)  # 80% match = duplicate
```

---

## DataClassifier

### Class: `DataClassifier`

Classification engine for data quality assessment.

#### Constructor
```python
DataClassifier(config: Dict = None)
```

#### Methods

### `classify(data: Dict, existing_data: List[Dict] = None, reference_data: Dict = None) -> Dict`
Classify a data record.

**Parameters:**
- `data` (Dict): Data to classify
- `existing_data` (List[Dict], optional): Existing records
- `reference_data` (Dict, optional): Reference schema

**Returns:**
- `Dict`: Classification result

**Classification Types:**
- `'unique'` - New, non-redundant data
- `'redundant'` - High similarity to existing
- `'false_positive'` - Doesn't match schema
- `'suspicious'` - Anomalous patterns
- `'incomplete'` - Missing critical fields

**Example:**
```python
classifier = DataClassifier()
data = {'id': '1', 'name': 'John'}
result = classifier.classify(data)

print(f"Classification: {result['classification']}")
print(f"Confidence: {result['confidence']:.1%}")
```

---

### `classify_batch(data_list: List[Dict], existing_data: List[Dict] = None, reference_data: Dict = None) -> List[Dict]`
Classify multiple records.

**Parameters:**
- `data_list` (List[Dict]): Records to classify
- `existing_data` (List[Dict], optional): Existing records
- `reference_data` (Dict, optional): Reference schema

**Returns:**
- `List[Dict]`: Classification results

**Example:**
```python
batch = [
    {'id': '1', 'name': 'John'},
    {'id': '2', 'name': 'Jane'},
    {'id': '1', 'name': 'John'}  # Redundant
]

results = classifier.classify_batch(batch)
```

---

### `get_high_confidence_records(classification_results: List[Dict], min_confidence: float = 0.8, classification_type: str = None) -> List[Dict]`
Filter results by confidence and type.

**Parameters:**
- `classification_results` (List[Dict]): Classification results
- `min_confidence` (float): Minimum confidence threshold
- `classification_type` (str, optional): Filter by classification

**Returns:**
- `List[Dict]`: Filtered results

**Example:**
```python
high_confidence = classifier.get_high_confidence_records(
    results,
    min_confidence=0.9,
    classification_type='redundant'
)
```

---

### `update_thresholds(redundancy_threshold: float = None, false_positive_confidence: float = None)`
Update classification thresholds.

**Parameters:**
- `redundancy_threshold` (float): Threshold for redundancy (0-1)
- `false_positive_confidence` (float): Threshold for false positive (0-1)

**Example:**
```python
classifier.update_thresholds(
    redundancy_threshold=0.90,
    false_positive_confidence=0.65
)
```

---

## CloudDatabaseAdapter

### Class: `CloudDatabaseAdapter`

Cloud database abstraction layer.

#### Constructor
```python
CloudDatabaseAdapter(config: Dict = None)
```

#### Methods

### `connect() -> bool`
Establish database connection.

**Returns:**
- `bool`: Connection success

**Example:**
```python
db = CloudDatabaseAdapter()
if db.connect():
    print("Connected")
else:
    print("Connection failed")
```

---

### `disconnect()`
Close database connection.

**Example:**
```python
db.disconnect()
```

---

### `insert(table: str, data: Dict, skip_duplicates: bool = True) -> Tuple[bool, str, Optional[str]]`
Insert a record.

**Parameters:**
- `table` (str): Table/collection name
- `data` (Dict): Data to insert
- `skip_duplicates` (bool): Skip if duplicate

**Returns:**
- `Tuple[bool, str, Optional[str]]`: (success, message, record_id)

**Example:**
```python
success, message, record_id = db.insert(
    'users',
    {'email': 'user@example.com', 'name': 'User'}
)
print(f"Record ID: {record_id}")
```

---

### `query(table: str, filters: Dict = None, limit: int = 1000) -> List[Dict]`
Query records from table.

**Parameters:**
- `table` (str): Table name
- `filters` (Dict, optional): Query filters
- `limit` (int): Max records to return

**Returns:**
- `List[Dict]`: Matching records

**Example:**
```python
records = db.query('users', filters={'status': 'active'}, limit=100)
```

---

### `update(table: str, record_id: str, data: Dict) -> bool`
Update a record.

**Parameters:**
- `table` (str): Table name
- `record_id` (str): Record ID
- `data` (Dict): Updated data

**Returns:**
- `bool`: Success status

**Example:**
```python
success = db.update('users', 'user_123', {'status': 'inactive'})
```

---

### `delete(table: str, record_id: str) -> bool`
Delete a record.

**Parameters:**
- `table` (str): Table name
- `record_id` (str): Record ID

**Returns:**
- `bool`: Success status

**Example:**
```python
success = db.delete('users', 'user_123')
```

---

### `bulk_insert(table: str, data_list: List[Dict]) -> Dict`
Bulk insert multiple records.

**Parameters:**
- `table` (str): Table name
- `data_list` (List[Dict]): Records to insert

**Returns:**
- `Dict`: Summary with counts

**Example:**
```python
summary = db.bulk_insert('users', large_user_list)
print(f"Inserted: {summary['inserted']}")
print(f"Failed: {summary['failed']}")
```

---

### `get_all_records(table: str) -> List[Dict]`
Retrieve all records from table.

**Returns:**
- `List[Dict]`: All records

**Example:**
```python
all_users = db.get_all_records('users')
```

---

## DataProcessingOrchestrator

### Class: `DataProcessingOrchestrator`

Main orchestrator coordinating entire pipeline.

#### Methods

### `process_and_store_data(data: Dict, table: str, schema: Dict = None, existing_data: List[Dict] = None) -> Dict`
Process and store a single record through complete pipeline.

**Parameters:**
- `data` (Dict): Record to process
- `table` (str): Database table
- `schema` (Dict, optional): Schema for validation
- `existing_data` (List[Dict], optional): Existing records for duplicate check

**Returns:**
- `Dict`: Processing result

**Result Structure:**
```python
{
    'success': bool,
    'record_id': str,
    'validation': {...},
    'duplicate_check': {...},
    'classification': {...},
    'database_operation': {...},
    'errors': [str]
}
```

**Example:**
```python
orchestrator = DataProcessingOrchestrator()
result = orchestrator.process_and_store_data(
    data={'id': '1', 'name': 'John'},
    table='users',
    existing_data=[]
)

if result['success']:
    print(f"Stored with ID: {result['record_id']}")
```

---

### `batch_process_data(data_list: List[Dict], table: str, schema: Dict = None) -> Dict`
Process multiple records in batch.

**Parameters:**
- `data_list` (List[Dict]): Records to process
- `table` (str): Database table
- `schema` (Dict, optional): Schema for validation

**Returns:**
- `Dict`: Batch summary

**Example:**
```python
summary = orchestrator.batch_process_data(
    [{'id': '1'}, {'id': '2'}],
    'users'
)
print(f"Successful: {summary['successful']}/{summary['total_records']}")
```

---

### `validate_database_quality(table: str) -> Dict`
Assess database quality.

**Returns:**
- `Dict`: Quality assessment

**Example:**
```python
assessment = orchestrator.validate_database_quality('users')
print(f"Integrity: {assessment['integrity_check']['integrity_score']:.1%}")
```

---

### `cleanup_database(table: str) -> Dict`
Remove duplicates from database.

**Returns:**
- `Dict`: Cleanup results

**Example:**
```python
cleanup = orchestrator.cleanup_database('users')
print(f"Removed: {cleanup['duplicates_removed']} duplicates")
```

---

## Utility Classes

### Class: `DataUtils`

Static utility functions for data processing.

#### Methods

### `normalize_data(data: Dict) -> Dict`
Normalize data for consistent comparison.

```python
from utils import DataUtils

normalized = DataUtils.normalize_data({'Name': '  John  '})
# Result: {'name': 'john'}
```

---

### `generate_hash(data: Dict) -> str`
Generate SHA256 hash for data fingerprinting.

```python
hash_val = DataUtils.generate_hash(data)
```

---

### `calculate_similarity(str1: str, str2: str) -> float`
Calculate similarity between two strings (0.0-1.0).

```python
sim = DataUtils.calculate_similarity("hello", "hallo")
# Result: 0.83
```

---

### `calculate_field_similarity(data1: Dict, data2: Dict) -> float`
Calculate average similarity across all fields.

```python
sim = DataUtils.calculate_field_similarity(
    {'name': 'John', 'email': 'john@ex.com'},
    {'name': 'John', 'email': 'john@ex.com'}
)
# Result: 1.0
```

---

### `calculate_completeness(data: Dict) -> float`
Calculate data completeness (0.0-1.0).

```python
completeness = DataUtils.calculate_completeness(
    {'name': 'John', 'email': None}
)
# Result: 0.5 (50% complete)
```

---

### Class: `ValidationResult`

Result object from validation operations.

**Attributes:**
- `is_valid` (bool): Validation passed
- `message` (str): Result message
- `details` (Dict): Detailed information

**Methods:**
- `to_dict()` -> Dict: Convert to dictionary

---

### Class: `DuplicateResult`

Result object from duplicate detection.

**Attributes:**
- `is_duplicate` (bool): Is duplicate
- `similarity` (float): Similarity score (0-1)
- `matching_record` (Dict): Matching record (if duplicate)
- `reason` (str): Detection reason

**Methods:**
- `to_dict()` -> Dict: Convert to dictionary

---

## Configuration Reference

### VALIDATION_CONFIG
```python
VALIDATION_CONFIG = {
    'required_fields': [],
    'data_types': {},
    'max_string_length': 1000,
    'allow_null': False,
    'strict_mode': True
}
```

### DUPLICATE_DETECTION
```python
DUPLICATE_DETECTION = {
    'enabled': True,
    'strategies': ['exact_match', 'semantic_similarity', 'fuzzy_match'],
    'similarity_threshold': 0.85,
    'check_fields': None
}
```

### CLASSIFICATION_CONFIG
```python
CLASSIFICATION_CONFIG = {
    'redundancy_threshold': 0.95,
    'false_positive_confidence': 0.7,
    'enable_ml_classification': False
}
```

### DATABASE_CONFIG
```python
DATABASE_CONFIG = {
    'type': 'cloud',
    'connection_string': 'your_connection_string',
    'timeout': 30,
    'retry_attempts': 3
}
```

---

**Version:** 1.0.0
**Last Updated:** 2024
