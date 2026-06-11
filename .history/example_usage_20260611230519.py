"""
Example usage of the Data Validation and Deduplication System
"""
from orchestrator import DataProcessingOrchestrator
from config import VALIDATION_CONFIG
import json


def print_result(title: str, data: dict):
    """Pretty print results"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(json.dumps(data, indent=2, default=str))


def example_1_basic_validation():
    """Example 1: Basic data validation"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Data Validation")
    print("="*60)
    
    orchestrator = DataProcessingOrchestrator()
    
    # Valid data
    valid_data = {
        'user_id': '12345',
        'email': 'john@example.com',
        'name': 'John Doe',
        'age': 30
    }
    
    # Invalid data (missing fields)
    invalid_data = {
        'user_id': '12346'
    }
    
    print("\nValidating valid data...")
    result = orchestrator.validator.validate(valid_data)
    print(f"Result: {result}")
    
    print("\nValidating invalid data (incomplete)...")
    result = orchestrator.validator.validate(invalid_data)
    print(f"Result: {result}")


def example_2_duplicate_detection():
    """Example 2: Duplicate detection with multiple strategies"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Duplicate Detection")
    print("="*60)
    
    orchestrator = DataProcessingOrchestrator()
    
    # Reference data (existing database records)
    existing_records = [
        {
            'user_id': '001',
            'email': 'alice@example.com',
            'name': 'Alice Johnson',
            'status': 'active'
        },
        {
            'user_id': '002',
            'email': 'bob@example.com',
            'name': 'Bob Smith',
            'status': 'active'
        }
    ]
    
    # Test cases
    test_cases = [
        {
            'name': 'Exact duplicate',
            'data': {
                'user_id': '001',
                'email': 'alice@example.com',
                'name': 'Alice Johnson',
                'status': 'active'
            }
        },
        {
            'name': 'Fuzzy match (slight variations)',
            'data': {
                'user_id': '001',
                'email': 'alice.johnson@example.com',
                'name': 'Alice J.',
                'status': 'active'
            }
        },
        {
            'name': 'Unique data',
            'data': {
                'user_id': '003',
                'email': 'charlie@example.com',
                'name': 'Charlie Brown',
                'status': 'active'
            }
        }
    ]
    
    for test in test_cases:
        print(f"\nTesting: {test['name']}")
        result = orchestrator.duplicate_detector.check_against_database(
            test['data'], existing_records
        )
        print(f"Is Duplicate: {result.is_duplicate}")
        print(f"Similarity: {result.similarity:.1%}")
        print(f"Reason: {result.reason}")


def example_3_data_classification():
    """Example 3: Data classification"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Data Classification")
    print("="*60)
    
    orchestrator = DataProcessingOrchestrator()
    
    existing_data = [
        {'product_id': 'P001', 'name': 'Laptop', 'price': 999.99},
        {'product_id': 'P002', 'name': 'Mouse', 'price': 29.99}
    ]
    
    # Test different data types
    test_data = [
        {
            'name': 'Unique product',
            'data': {'product_id': 'P003', 'name': 'Keyboard', 'price': 79.99}
        },
        {
            'name': 'Redundant product',
            'data': {'product_id': 'P001', 'name': 'Laptop Computer', 'price': 999.99}
        },
        {
            'name': 'Incomplete product (missing price)',
            'data': {'product_id': 'P004', 'name': 'Monitor'}
        }
    ]
    
    for test in test_data:
        print(f"\nClassifying: {test['name']}")
        result = orchestrator.classifier.classify(test['data'], existing_data)
        print(f"Classification: {result['classification']}")
        print(f"Confidence: {result['confidence']:.1%}")


def example_4_end_to_end_pipeline():
    """Example 4: Complete end-to-end processing pipeline"""
    print("\n" + "="*60)
    print("EXAMPLE 4: End-to-End Data Processing Pipeline")
    print("="*60)
    
    orchestrator = DataProcessingOrchestrator()
    
    # Simulate connecting to database
    orchestrator.database.is_connected = True
    
    table_name = 'users'
    
    # Existing database records
    existing_records = [
        {
            'id': '1',
            'email': 'user1@example.com',
            'name': 'User One',
            'role': 'admin'
        }
    ]
    
    # New data to process
    new_data = {
        'id': '2',
        'email': 'user2@example.com',
        'name': 'User Two',
        'role': 'user'
    }
    
    print(f"\\nProcessing new record into table '{table_name}'...")
    result = orchestrator.process_and_store_data(
        new_data, table_name, existing_data=existing_records
    )
    
    print_result("Processing Result", result)


def example_5_batch_processing():
    \"\"\"Example 5: Batch processing multiple records\"\"\"
    print("\\n" + "="*60)
    print("EXAMPLE 5: Batch Data Processing")
    print("="*60)
    
    orchestrator = DataProcessingOrchestrator()
    orchestrator.database.is_connected = True
    
    table_name = 'products'
    
    # Batch of data records
    batch_data = [
        {'product_id': 'PROD001', 'name': 'Product A', 'stock': 100},
        {'product_id': 'PROD002', 'name': 'Product B', 'stock': 50},
        {'product_id': 'PROD001', 'name': 'Product A', 'stock': 100},  # Duplicate
        {'product_id': 'PROD003', 'name': 'Product C'},  # Incomplete
        {'product_id': 'PROD004', 'name': 'Product D', 'stock': 75}
    ]
    
    print(f"\\nProcessing {len(batch_data)} records in batch...")
    summary = orchestrator.batch_process_data(batch_data, table_name)
    
    print_result("Batch Processing Summary", summary)


def example_6_database_quality():
    \"\"\"Example 6: Database quality assessment\"\"\"
    print("\\n" + "="*60)
    print("EXAMPLE 6: Database Quality Assessment")
    print("="*60)
    
    orchestrator = DataProcessingOrchestrator()
    orchestrator.database.is_connected = True
    
    table_name = 'test_table'
    
    print(f"\\nAssessing quality of table '{table_name}'...")
    assessment = orchestrator.validate_database_quality(table_name)
    
    print_result("Database Quality Assessment", assessment)


def example_7_system_configuration():
    \"\"\"Example 7: Configuring system parameters\"\"\"
    print("\\n" + "="*60)
    print("EXAMPLE 7: System Configuration")
    print("="*60)
    
    orchestrator = DataProcessingOrchestrator()
    
    print("\\nCurrent system configuration:")
    status = orchestrator.get_system_status()
    print(f"Database Connected: {status['database_connected']}")
    print(f"Components: {list(status['components'].keys())}")
    
    print("\\nUpdating configuration...")
    
    new_dedup_config = {
        'strategies': ['exact_match', 'fuzzy_match'],
        'similarity_threshold': 0.80
    }
    orchestrator.configure_deduplication(new_dedup_config)
    
    print("Configuration updated successfully")


def run_all_examples():
    \"\"\"Run all examples\"\"\"
    print("\\n" + "#"*60)
    print("DATA VALIDATION AND DEDUPLICATION SYSTEM - EXAMPLES")
    print("#"*60)
    
    try:
        example_1_basic_validation()
        example_2_duplicate_detection()
        example_3_data_classification()
        example_4_end_to_end_pipeline()
        example_5_batch_processing()
        example_6_database_quality()
        example_7_system_configuration()
        
        print("\\n" + "#"*60)
        print("ALL EXAMPLES COMPLETED SUCCESSFULLY")
        print("#"*60)
    
    except Exception as e:
        print(f"\\nError running examples: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_examples()
