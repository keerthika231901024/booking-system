"""
Logger Configuration Module
Provides centralized logging configuration with file output and timestamps
"""

import logging
from datetime import datetime
import os


class LoggerManager:
    """Manages application-wide logging configuration"""
    
    _instance = None
    _logger = None
    
    def __new__(cls):
        """Implement singleton pattern for logger"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize logger with file handler and formatting"""
        if self._logger is None:
            self._setup_logger()
    
    def _setup_logger(self):
        """Configure logger with file output and timestamp format"""
        # Create logs directory if it doesn't exist
        log_dir = 'logs'
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Create logger
        self._logger = logging.getLogger('BookingSystem')
        self._logger.setLevel(logging.DEBUG)
        
        # Create file handler with timestamp in filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = os.path.join(log_dir, f'booking_system_{timestamp}.log')
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        
        # Create console handler for critical errors
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.ERROR)
        
        # Create formatter with timestamp
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to logger
        self._logger.addHandler(file_handler)
        self._logger.addHandler(console_handler)
        
        self._logger.info('='*50)
        self._logger.info('Booking Management System - Logger Initialized')
        self._logger.info('='*50)
    
    def get_logger(self):
        """Return the configured logger instance"""
        return self._logger
    
    def log_error(self, exception, context=None):
        """
        Log exception with context information
        
        Args:
            exception: The exception object to log
            context: Additional context information (dict)
        """
        error_msg = f"Exception occurred: {exception.__class__.__name__} - {str(exception)}"
        
        if context:
            error_msg += f" | Context: {context}"
        
        self._logger.error(error_msg, exc_info=True)
    
    def log_operation(self, operation, status, details=None):
        """
        Log booking operations
        
        Args:
            operation: Operation name (e.g., 'CREATE_BOOKING')
            status: Operation status ('SUCCESS' or 'FAILED')
            details: Additional details (dict)
        """
        log_msg = f"Operation: {operation} - Status: {status}"
        
        if details:
            log_msg += f" | Details: {details}"
        
        if status == 'SUCCESS':
            self._logger.info(log_msg)
        else:
            self._logger.warning(log_msg)


# Global logger instance
logger_manager = LoggerManager()
logger = logger_manager.get_logger()
