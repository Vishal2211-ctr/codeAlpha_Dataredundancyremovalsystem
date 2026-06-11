"""
Logging utility for the Data Validation System
"""
import logging
import sys
from datetime import datetime
from config import LOGGING_CONFIG


class Logger:
    """Centralized logging handler for the system"""
    
    _instance = None
    _logger = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Logger, cls).__new__(cls)
            cls._instance._setup_logger()
        return cls._instance
    
    def _setup_logger(self):
        """Initialize the logger with file and console handlers"""
        level = getattr(logging, LOGGING_CONFIG['level'])
        self._logger = logging.getLogger('DataValidationSystem')
        self._logger.setLevel(level)
        
        # Clear existing handlers
        self._logger.handlers = []
        
        # File handler
        file_handler = logging.FileHandler(LOGGING_CONFIG['log_file'])
        file_handler.setLevel(level)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self._logger.addHandler(file_handler)
        
        if LOGGING_CONFIG['console_output']:
            self._logger.addHandler(console_handler)
    
    def get_logger(self):
        """Return the configured logger instance"""
        return self._logger


# Singleton instance
def get_logger():
    """Get the global logger instance"""
    return Logger().get_logger()


def log_operation(operation_type: str, status: str, details: dict = None):
    """Log an operation with structured details"""
    logger = get_logger()
    message = f"[{operation_type}] Status: {status}"
    if details:
        message += f" | Details: {details}"
    
    if status == 'SUCCESS':
        logger.info(message)
    elif status == 'WARNING':
        logger.warning(message)
    else:
        logger.error(message)
