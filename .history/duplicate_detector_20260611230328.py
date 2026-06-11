"""
Duplicate Detection Module - Identifies duplicate and redundant data
"""
from typing import Dict, List, Optional, Tuple
from utils import DataUtils, DuplicateResult
from logger import get_logger
from config import DUPLICATE_DETECTION


class DuplicateDetector:
    """Detects duplicate records using multiple strategies"""
    
    def __init__(self, config: Dict = None):
        self.config = config or DUPLICATE_DETECTION
        self.logger = get_logger()
        self.strategies = self.config.get('strategies', ['exact_match', 'fuzzy_match'])
        self.similarity_threshold = self.config.get('similarity_threshold', 0.85)
    
    def check_against_database(self, new_data: Dict, existing_data: List[Dict],
                               key_fields: Optional[List[str]] = None) -> DuplicateResult:
        """
        Check new data against existing database records
        
        Args:
            new_data: New data record to check
            existing_data: List of existing records in database
            key_fields: Fields to prioritize in comparison (optional)
        
        Returns:
            DuplicateResult with findings
        """
        if not existing_data:
            return DuplicateResult(
                is_duplicate=False,
                similarity=0.0,
                reason="No existing data to compare against"
            )
        
        # Try exact match first (fastest)
        if 'exact_match' in self.strategies:
            exact_result = self._exact_match(new_data, existing_data, key_fields)
            if exact_result.is_duplicate:
                return exact_result
        
        # Try semantic similarity
        if 'semantic_similarity' in self.strategies:
            semantic_result = self._semantic_similarity(new_data, existing_data)
            if semantic_result.is_duplicate:
                return semantic_result
        
        # Try fuzzy matching
        if 'fuzzy_match' in self.strategies:
            fuzzy_result = self._fuzzy_match(new_data, existing_data, key_fields)
            if fuzzy_result.is_duplicate:
                return fuzzy_result
        
        # No duplicates found
        return DuplicateResult(
            is_duplicate=False,
            similarity=0.0,
            reason="Data does not match any existing records"
        )
    
    def _exact_match(self, new_data: Dict, existing_data: List[Dict],
                     key_fields: Optional[List[str]] = None) -> DuplicateResult:
        """
        Check for exact matches using data hashing or field-by-field comparison
        """
        new_normalized = DataUtils.normalize_data(new_data)
        new_hash = DataUtils.generate_hash(new_data)
        
        for existing in existing_data:
            existing_hash = DataUtils.generate_hash(existing)
            
            if new_hash == existing_hash:
                return DuplicateResult(
                    is_duplicate=True,
                    similarity=1.0,
                    matching_record=existing,
                    reason="Exact hash match found"
                )
            
            # Compare key fields if specified
            if key_fields:
                if self._compare_key_fields(new_normalized, existing, key_fields):
                    return DuplicateResult(
                        is_duplicate=True,
                        similarity=1.0,
                        matching_record=existing,
                        reason=f"Key fields match: {key_fields}"
                    )
        
        return DuplicateResult(is_duplicate=False, similarity=0.0)
    
    def _fuzzy_match(self, new_data: Dict, existing_data: List[Dict],
                     key_fields: Optional[List[str]] = None) -> DuplicateResult:
        """
        Check for fuzzy matches (high similarity but not exact)
        """
        best_match = None
        best_similarity = 0.0
        
        fields_to_check = key_fields or list(new_data.keys())
        
        for existing in existing_data:
            similarity = DataUtils.calculate_field_similarity(new_data, existing)
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = existing
        
        if best_similarity >= self.similarity_threshold:
            return DuplicateResult(
                is_duplicate=True,
                similarity=best_similarity,
                matching_record=best_match,
                reason=f"Fuzzy match with {best_similarity:.1%} similarity"
            )
        
        return DuplicateResult(is_duplicate=False, similarity=best_similarity)
    
    def _semantic_similarity(self, new_data: Dict, existing_data: List[Dict]) -> DuplicateResult:
        """
        Check for semantic similarity (meaning-based comparison)
        This is a simplified version; in production, use embeddings or NLP
        """
        best_match = None
        best_similarity = 0.0
        
        for existing in existing_data:
            # For each text field, calculate similarity
            similarities = []
            
            for key in new_data:
                if key in existing and isinstance(new_data[key], str):
                    sim = DataUtils.calculate_similarity(
                        str(new_data[key]).lower(),
                        str(existing[key]).lower()
                    )
                    similarities.append(sim)
            
            if similarities:
                avg_similarity = sum(similarities) / len(similarities)
                
                if avg_similarity > best_similarity:
                    best_similarity = avg_similarity
                    best_match = existing
        
        if best_similarity >= self.similarity_threshold:
            return DuplicateResult(
                is_duplicate=True,
                similarity=best_similarity,
                matching_record=best_match,
                reason=f"Semantic match with {best_similarity:.1%} similarity"
            )
        
        return DuplicateResult(is_duplicate=False, similarity=best_similarity)
    
    def _compare_key_fields(self, new_data: Dict, existing_data: Dict,
                           key_fields: List[str]) -> bool:
        """Compare only specified key fields for exact match"""
        for key_field in key_fields:
            if key_field not in new_data or key_field not in existing_data:
                return False
            
            new_val = str(new_data.get(key_field, "")).lower().strip()
            existing_val = str(existing_data.get(key_field, "")).lower().strip()
            
            if new_val != existing_val:
                return False
        
        return True
    
    def find_internal_duplicates(self, data_list: List[Dict]) -> List[Tuple[int, int, float]]:
        """
        Find duplicate pairs within a dataset
        Returns list of (index1, index2, similarity) tuples
        """
        duplicates = []
        
        for i in range(len(data_list)):
            for j in range(i + 1, len(data_list)):
                similarity = DataUtils.calculate_field_similarity(data_list[i], data_list[j])
                
                if similarity >= self.similarity_threshold:
                    duplicates.append((i, j, similarity))
        
        self.logger.info(f"Found {len(duplicates)} duplicate pairs in dataset")
        return duplicates
    
    def deduplicate_list(self, data_list: List[Dict], keep_first: bool = True) -> List[Dict]:
        """
        Remove duplicates from a list of records
        
        Args:
            data_list: List of data records
            keep_first: If True, keep first occurrence; else keep last
        
        Returns:
            Deduplicated list
        """
        unique_records = []
        seen_hashes = set()
        
        iterator = enumerate(data_list) if keep_first else reversed(list(enumerate(data_list)))
        
        for idx, record in iterator:
            record_hash = DataUtils.generate_hash(record)
            
            if record_hash not in seen_hashes:
                seen_hashes.add(record_hash)
                unique_records.append(record)
        
        if not keep_first:
            unique_records.reverse()
        
        removed_count = len(data_list) - len(unique_records)
        self.logger.info(f"Deduplication: Removed {removed_count} duplicate records")
        
        return unique_records
    
    def set_strategies(self, strategies: List[str]):
        """Update duplicate detection strategies"""
        self.strategies = strategies
        self.logger.info(f"Detection strategies updated to: {strategies}")
    
    def set_similarity_threshold(self, threshold: float):
        """Update similarity threshold for fuzzy matching"""
        if 0 <= threshold <= 1:
            self.similarity_threshold = threshold
            self.logger.info(f"Similarity threshold updated to {threshold:.2%}")
        else:
            self.logger.warning("Threshold must be between 0 and 1")
