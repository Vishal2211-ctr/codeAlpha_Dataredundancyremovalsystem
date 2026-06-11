"""
Database Integration Module - Cloud database abstraction and operations
"""
from typing import Dict, List, Any, Optional, Tuple
from abc import ABC, abstractmethod
from datetime import datetime
from utils import DataUtils
from logger import get_logger
from config import DATABASE_CONFIG, DATA_RETENTION


class Database(ABC):
    """Abstract base class for database implementations"""
    
    @abstractmethod
    def connect(self) -> bool:
        """Establish database connection"""
        pass
    
    @abstractmethod
    def disconnect(self):
        """Close database connection"""
        pass
    
    @abstractmethod
    def insert(self, table: str, data: Dict) -> Tuple[bool, str, Optional[str]]:
        """Insert a record; returns (success, message, record_id)"""
        pass
    
    @abstractmethod
    def query(self, table: str, filters: Dict = None) -> List[Dict]:
        """Query records from table"""
        pass
    
    @abstractmethod
    def update(self, table: str, record_id: str, data: Dict) -> bool:
        """Update a record"""
        pass
    
    @abstractmethod
    def delete(self, table: str, record_id: str) -> bool:
        """Delete a record"""
        pass


class CloudDatabaseAdapter(Database):
    """Adapter for cloud database operations (Firebase, MongoDB, AWS, etc.)"""
    
    def __init__(self, config: Dict = None):
        self.config = config or DATABASE_CONFIG
        self.logger = get_logger()
        self.is_connected = False
        self.client = None
        self.db = None
    
    def connect(self) -> bool:
        """Initialize cloud database connection"""
        try:
            # This is a template for actual cloud DB implementation
            # In production, implement for specific cloud provider (Firebase, MongoDB, etc.)
            
            db_type = self.config.get('type', 'cloud')
            connection_string = self.config.get('connection_string')
            
            self.logger.info(f"Connecting to {db_type} database: {connection_string[:50]}...")
            
            # Placeholder for actual connection logic
            self.is_connected = True
            self.logger.info("Database connection established")
            
            return True
        except Exception as e:
            self.logger.error(f"Database connection failed: {str(e)}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.is_connected:
            self.is_connected = False
            self.logger.info("Database connection closed")
    
    def insert(self, table: str, data: Dict,
               skip_duplicates: bool = True) -> Tuple[bool, str, Optional[str]]:
        """
        Insert a record into the database
        
        Args:
            table: Table/collection name
            data: Data to insert
            skip_duplicates: If True, skip if duplicate exists
        
        Returns:
            (success, message, record_id)
        """
        if not self.is_connected:
            return False, "Database not connected", None
        
        try:
            # Add metadata
            record = data.copy()
            record['_created_at'] = datetime.utcnow().isoformat()
            record['_data_hash'] = DataUtils.generate_hash(data)
            
            # In production, implement actual insertion logic
            record_id = self._generate_record_id()
            
            self.logger.info(f"Record inserted into {table}: {record_id}")
            return True, f"Record inserted successfully (ID: {record_id})", record_id
        
        except Exception as e:
            error_msg = f"Insertion failed: {str(e)}"
            self.logger.error(error_msg)
            return False, error_msg, None
    
    def query(self, table: str, filters: Dict = None,
              limit: int = 1000) -> List[Dict]:
        """
        Query records from the database
        
        Args:
            table: Table/collection name
            filters: Query filters
            limit: Maximum records to return
        
        Returns:
            List of matching records
        """
        if not self.is_connected:
            self.logger.warning("Database not connected for query")
            return []
        
        try:
            # In production, implement actual query logic based on filters
            self.logger.info(f"Query executed on {table} with filters: {filters}")
            return []  # Placeholder
        
        except Exception as e:
            self.logger.error(f"Query failed: {str(e)}")
            return []
    
    def update(self, table: str, record_id: str, data: Dict) -> bool:
        """Update a record in the database"""
        if not self.is_connected:
            self.logger.warning("Database not connected for update")
            return False
        
        try:
            update_data = data.copy()
            update_data['_updated_at'] = datetime.utcnow().isoformat()
            
            # In production, implement actual update logic
            self.logger.info(f"Record updated in {table}: {record_id}")
            return True
        
        except Exception as e:
            self.logger.error(f"Update failed: {str(e)}")
            return False
    
    def delete(self, table: str, record_id: str) -> bool:
        """Delete a record from the database"""
        if not self.is_connected:
            self.logger.warning("Database not connected for delete")
            return False
        
        try:
            # In production, implement actual delete logic
            self.logger.info(f"Record deleted from {table}: {record_id}")
            return True
        
        except Exception as e:
            self.logger.error(f"Delete failed: {str(e)}")
            return False
    
    def _generate_record_id(self) -> str:
        """Generate a unique record ID"""
        import uuid
        return str(uuid.uuid4())
    
    def bulk_insert(self, table: str, data_list: List[Dict]) -> Dict:
        """
        Insert multiple records in batch
        
        Returns:
            {
                'total': total records processed,
                'inserted': successfully inserted,
                'skipped': duplicate/invalid records,
                'failed': insertion failures
            }
        """
        results = {'total': 0, 'inserted': 0, 'skipped': 0, 'failed': 0}
        
        for data in data_list:
            results['total'] += 1
            success, message, record_id = self.insert(table, data)
            
            if success:
                results['inserted'] += 1
            elif 'duplicate' in message.lower():
                results['skipped'] += 1
            else:
                results['failed'] += 1
        
        self.logger.info(f"Bulk insert summary for {table}: {results}")
        return results
    
    def get_all_records(self, table: str) -> List[Dict]:
        """Retrieve all records from a table"""
        return self.query(table)
    
    def get_record_count(self, table: str) -> int:
        """Get total record count in a table"""
        records = self.get_all_records(table)
        return len(records)


class DatabaseValidator:
    """Validates database operations and integrity"""
    
    def __init__(self, db: Database):
        self.db = db
        self.logger = get_logger()
    
    def validate_insertion(self, table: str, data: Dict) -> Tuple[bool, str]:
        """Validate data before insertion"""
        if not data:
            return False, "Data cannot be empty"
        
        if not isinstance(data, dict):
            return False, "Data must be a dictionary"
        
        # Add more validation as needed
        return True, "Data is valid for insertion"
    
    def check_data_integrity(self, table: str) -> Dict:
        """Check database integrity"""
        try:
            records = self.db.get_all_records(table)
            
            total = len(records)
            hashed = set()
            duplicates = 0
            
            for record in records:
                record_hash = DataUtils.generate_hash(record)
                if record_hash in hashed:
                    duplicates += 1
                else:
                    hashed.add(record_hash)
            
            integrity_score = (total - duplicates) / total if total > 0 else 0
            
            return {
                'table': table,
                'total_records': total,
                'duplicates_found': duplicates,
                'unique_records': total - duplicates,
                'integrity_score': integrity_score
            }
        
        except Exception as e:
            self.logger.error(f"Integrity check failed: {str(e)}")
            return {}


class DataRepository:
    """High-level repository pattern for data operations"""
    
    def __init__(self, db: Database):
        self.db = db
        self.validator = DatabaseValidator(db)
        self.logger = get_logger()
    
    def save_unique_data(self, table: str, data: Dict, existing_data: List[Dict],
                        detector: 'DuplicateDetector' = None) -> Tuple[bool, str]:
        """
        Save data only if it's unique
        
        Args:
            table: Table name
            data: Data to save
            existing_data: Existing records for duplicate check
            detector: DuplicateDetector instance
        
        Returns:
            (success, message)
        """
        # Validate data
        is_valid, validation_msg = self.validator.validate_insertion(table, data)
        if not is_valid:
            return False, validation_msg
        
        # Check for duplicates if detector provided
        if detector:
            dup_result = detector.check_against_database(data, existing_data)
            if dup_result.is_duplicate:
                return False, f"Data is duplicate (Similarity: {dup_result.similarity:.1%})"
        
        # Insert unique data
        success, message, record_id = self.db.insert(table, data)
        return success, message
    
    def cleanup_duplicates(self, table: str) -> int:
        """
        Identify and remove duplicate records from database
        
        Returns:
            Number of duplicates removed
        """
        records = self.db.get_all_records(table)
        unique_records = []
        removed = 0
        
        seen_hashes = set()
        
        for record in records:
            record_hash = DataUtils.generate_hash(record)
            if record_hash not in seen_hashes:
                seen_hashes.add(record_hash)
                unique_records.append(record)
            else:
                removed += 1
                # In production, delete from DB
                # self.db.delete(table, record['_id'])
        
        self.logger.info(f"Cleanup completed: Removed {removed} duplicates from {table}")
        return removed
