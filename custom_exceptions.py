"""
Custom Exception Classes for Booking Management System
Provides standardized exception handling across the application
"""


class BookingException(Exception):
    """Base exception class for all booking-related errors"""
    
    def __init__(self, message, error_code=None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)
    
    def to_dict(self):
        """Convert exception to dictionary for consistent error response"""
        return {
            'error_type': self.__class__.__name__,
            'error_code': self.error_code,
            'message': self.message
        }


class BookingNotFoundError(BookingException):
    """Raised when a booking with given ID is not found"""
    
    def __init__(self, booking_id):
        message = f"Booking with ID '{booking_id}' not found in the system"
        super().__init__(message, error_code="BOOKING_NOT_FOUND")


class InvalidInputError(BookingException):
    """Raised when user provides invalid input"""
    
    def __init__(self, field_name, reason):
        message = f"Invalid input for '{field_name}': {reason}"
        super().__init__(message, error_code="INVALID_INPUT")


class DuplicateBookingError(BookingException):
    """Raised when attempting to create a duplicate booking"""
    
    def __init__(self, booking_id):
        message = f"Booking with ID '{booking_id}' already exists"
        super().__init__(message, error_code="DUPLICATE_BOOKING")


class BookingOperationError(BookingException):
    """Raised when a booking operation fails"""
    
    def __init__(self, operation, reason):
        message = f"Failed to {operation}: {reason}"
        super().__init__(message, error_code="OPERATION_FAILED")


class AuthenticationError(BookingException):
    """Raised when authentication fails"""
    
    def __init__(self, message="Authentication failed"):
        super().__init__(message, error_code="AUTH_FAILED")


class UserNotFoundError(BookingException):
    """Raised when user is not found"""
    
    def __init__(self, username):
        message = f"User '{username}' not found"
        super().__init__(message, error_code="USER_NOT_FOUND")


class DuplicateUserError(BookingException):
    """Raised when trying to create duplicate user"""
    
    def __init__(self, username):
        message = f"Username '{username}' already exists"
        super().__init__(message, error_code="DUPLICATE_USER")


class BookNotFoundError(BookingException):
    """Raised when book is not found"""
    
    def __init__(self, book_id):
        message = f"Book with ID '{book_id}' not found"
        super().__init__(message, error_code="BOOK_NOT_FOUND")


class InsufficientStockError(BookingException):
    """Raised when book stock is insufficient"""
    
    def __init__(self, book_title):
        message = f"Insufficient stock for '{book_title}'"
        super().__init__(message, error_code="INSUFFICIENT_STOCK")


class OrderCreationError(BookingException):
    """Raised when order creation fails"""
    
    def __init__(self, reason):
        message = f"Failed to create order: {reason}"
        super().__init__(message, error_code="ORDER_FAILED")
