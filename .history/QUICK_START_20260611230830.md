# Quick Start Guide

## Installation & Setup

### 1. Prerequisites
- Python 3.7+
- No external dependencies (uses only Python standard library)

### 2. Project Structure

```
codealpha/
├── config.py                    # Configuration settings
├── logger.py                    # Logging utility
├── utils.py                     # Core utilities and data classes
├── data_validator.py            # Data validation module
├── duplicate_detector.py        # Duplicate detection module
├── classifier.py                # Data classification module
├── database.py                  # Database integration
├── orchestrator.py              # Main orchestrator
├── example_usage.py             # Usage examples
├── test_system.py               # Unit tests
├── README.md                    # Main documentation
├── ARCHITECTURE.md              # Architecture details
└── QUICK_START.md               # This file
```

---

## 5-Minute Quick Start

### Step 1: Import the Orchestrator

```python
from orchestrator import DataProcessingOrchestrator

# Create orchestrator instance
orchestrator = DataProcessingOrchestrator()
```

### Step 2: Validate Data

```python
data = {
    'user_id': '12345',
    'email': 'john@example.com',
    'name': 'John Doe'
}

result = orchestrator.validator.validate(data)
if result.is_valid:
    print("✓ Data is valid")
else:
    print(f"✗ Validation errors: {result.message}")
```

### Step 3: Check for Duplicates

```python
existing_records = [
    {'user_id': '001', 'email': 'alice@example.com', 'name': 'Alice'}
]

dup_result = orchestrator.duplicate_detector.check_against_database(
    data, existing_records
)

if dup_result.is_duplicate:
    print(f"✗ Duplicate found (Similarity: {dup_result.similarity:.1%})")
else:
    print("✓ Data is unique")
```

### Step 4: Process & Store Data

```python
orchestrator.database.connect()

result = orchestrator.process_and_store_data(
    data=data,
    table='users',
    existing_data=existing_records
)

if result['success']:
    print(f"✓ Data stored successfully (ID: {result['record_id']})")
else:
    print(f"✗ Processing failed: {result['errors']}")

orchestrator.database.disconnect()
```

---

## Common Use Cases

### Use Case 1: Validate Form Input

```python
form_data = {
    'username': 'john_doe',
    'email': 'john@example.com',
    'password': 'secure_password',
    'age': 28
}

# Configure validation
orchestrator.validator.set_required_fields(['username', 'email', 'password'])
orchestrator.validator.set_data_types({
    'username': str,
    'email': str,
    'password': str,
    'age': int
})

# Validate
result = orchestrator.validator.validate(form_data)
print(f"Valid: {result.is_valid}")
```

### Use Case 2: Prevent Duplicate User Registration

```python
new_user = {
    'email': 'newuser@example.com',
    'name': 'New User'
}

# Get existing users
existing_users = orchestrator.database.get_all_records('users')

# Check for duplicate
dup_result = orchestrator.duplicate_detector.check_against_database(
    new_user, existing_users
)

if not dup_result.is_duplicate:
    orchestrator.database.insert('users', new_user)
    print("✓ User registered successfully")
else:
    print("✗ User already exists")
```

### Use Case 3: Batch Import Data

```python
csv_data = [
    {'product_id': 'P001', 'name': 'Laptop', 'price': 999.99},
    {'product_id': 'P002', 'name': 'Mouse', 'price': 29.99},
    {'product_id': 'P001', 'name': 'Laptop', 'price': 999.99},  # Duplicate
    {'product_id': 'P003', 'name': 'Keyboard'}  # Incomplete
]

orchestrator.database.connect()

summary = orchestrator.batch_process_data(csv_data, 'products')

print(f"Processed: {summary['processed']}")
print(f"Successful: {summary['successful']}")
print(f"Duplicates: {summary['duplicates_found']}")
print(f"Invalid: {summary['invalid_data']}")

orchestrator.database.disconnect()
```

### Use Case 4: Detect Data Quality Issues

```python
# Assess database quality
assessment = orchestrator.validate_database_quality('users')

print(f"Total Records: {assessment['integrity_check']['total_records']}")
print(f"Duplicates: {assessment['integrity_check']['duplicates_found']}")
print(f"Integrity: {assessment['integrity_check']['integrity_score']:.1%}")

# Show recommendations
for recommendation in assessment['recommendations']:
    print(f"→ {recommendation}")

# Cleanup if needed
if assessment['integrity_check']['duplicates_found'] > 0:
    cleanup = orchestrator.cleanup_database('users')
    print(f"Cleanup complete: {cleanup['duplicates_removed']} removed")
```

### Use Case 5: Classify Data Quality

```python
data_to_classify = {
    'product_id': 'P999',
    'name': 'New Product',
    'description': 'High quality product',
    'price': 99.99
}

existing_products = orchestrator.database.get_all_records('products')

classification = orchestrator.classifier.classify(
    data_to_classify, existing_products
)

print(f"Classification: {classification['classification']}")
print(f"Confidence: {classification['confidence']:.1%}")
print(f"Details: {classification['details']}")
```

---

## Configuration Quick Reference

### Validation Configuration

```python
# In config.py
VALIDATION_CONFIG = {
    'required_fields': ['id', 'email', 'name'],
    'data_types': {
        'id': str,
        'email': str,
        'name': str,
        'age': int
    },
    'max_string_length': 1000,
    'allow_null': False,
    'strict_mode': True
}
```

### Duplicate Detection Configuration

```python
DUPLICATE_DETECTION = {
    'enabled': True,
    'strategies': ['exact_match', 'fuzzy_match', 'semantic_similarity'],
    'similarity_threshold': 0.85,  # 85% match = duplicate
    'check_fields': None  # None = all fields
}
```

### Classification Configuration

```python
CLASSIFICATION_CONFIG = {
    'redundancy_threshold': 0.95,        # 95% similarity = redundant
    'false_positive_confidence': 0.7,    # 70% confidence = false positive
    'enable_ml_classification': False    # ML models (future)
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

## Troubleshooting

### Issue: "Data is valid but shouldn't be"

**Solution:** Check validation configuration
```python
# Verify configuration
orchestrator.validator.update_config({
    'required_fields': ['id', 'email'],
    'strict_mode': True
})

# Re-validate
result = orchestrator.validator.validate(data)
```

### Issue: "Duplicates not being detected"

**Solution:** Adjust similarity threshold
```python
# Lower threshold to catch more matches
orchestrator.duplicate_detector.set_similarity_threshold(0.75)

# Or add more detection strategies
orchestrator.duplicate_detector.set_strategies([
    'exact_match',
    'fuzzy_match',
    'semantic_similarity'
])
```

### Issue: "Database connection failed"

**Solution:** Check connection configuration
```python
# Verify connection
if not orchestrator.database.connect():
    print("Connection failed - check connection_string in config.py")
    # Update DATABASE_CONFIG
```

### Issue: "Classification confidence too high for false positives"

**Solution:** Adjust classification threshold
```python
# Lower confidence threshold
orchestrator.classifier.update_thresholds(
    false_positive_confidence=0.5
)
```

---

## Testing Your Setup

### Run All Tests

```bash
python test_system.py
```

### Run Examples

```bash
python example_usage.py
```

### Manual Testing

```python
from orchestrator import DataProcessingOrchestrator

orchestrator = DataProcessingOrchestrator()

# Test 1: Validation
data = {'id': '1', 'name': 'Test'}
result = orchestrator.validator.validate(data)
assert result.is_valid, "Validation failed"
print("✓ Test 1 passed")

# Test 2: Duplicate detection
existing = [{'id': '1', 'name': 'Test'}]
dup = orchestrator.duplicate_detector.check_against_database(data, existing)
assert dup.is_duplicate, "Should detect duplicate"
print("✓ Test 2 passed")

# Test 3: Classification
classification = orchestrator.classifier.classify(data, existing)
assert classification['classification'] == 'redundant', "Should classify as redundant"
print("✓ Test 3 passed")

print("\\n✓ All manual tests passed!")
```

---

## Next Steps

1. **Review Examples** - Check `example_usage.py` for more patterns
2. **Configure for Your Data** - Update `config.py` for your schema
3. **Integrate with Database** - Configure `DATABASE_CONFIG`
4. **Deploy** - Use in production with proper error handling
5. **Monitor** - Check logs and metrics regularly

---

## Performance Tips

### For Large Datasets
```python
# Process in batches
batch_size = 1000
for i in range(0, len(large_dataset), batch_size):
    batch = large_dataset[i:i+batch_size]
    orchestrator.batch_process_data(batch, 'table')
```

### For Real-Time Processing
```python
# Use exact match strategy only (fastest)
orchestrator.duplicate_detector.set_strategies(['exact_match'])
```

### For Accuracy
```python
# Use all strategies (slowest but most accurate)
orchestrator.duplicate_detector.set_strategies([
    'exact_match',
    'fuzzy_match',
    'semantic_similarity'
])
```

---

## Getting Help

1. Check the **README.md** for detailed documentation
2. Review **ARCHITECTURE.md** for system design
3. Look at **example_usage.py** for code examples
4. Check **test_system.py** for test cases
5. Review **logger.py** output for debug information

---

**Version:** 1.0.0
**Last Updated:** 2024
