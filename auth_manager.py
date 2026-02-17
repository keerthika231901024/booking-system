"""
Authentication Manager
Handles user registration, login, and session management
"""

from database_manager import DatabaseManager
from custom_exceptions import (
    AuthenticationError,
    UserNotFoundError,
    DuplicateUserError,
    InvalidInputError
)
from logger_config import logger_manager
import hashlib


class AuthManager:
    """
    Manages user authentication and session
    
    Features:
    - User registration
    - Login verification
    - Password hashing
    - Input validation
    """
    
    def __init__(self):
        """Initialize authentication manager"""
        self._db = DatabaseManager()
        self._logger = logger_manager.get_logger()
        self._logger.info('AuthManager initialized')
    
    def register_user(self, username: str, password: str, email: str = None) -> int:
        """
        Register a new user
        
        Args:
            username: Unique username
            password: Plain text password (will be hashed)
            email: Optional email address
        
        Returns:
            int: User ID of created user
        
        Raises:
            InvalidInputError: If validation fails
            DuplicateUserError: If username exists
        """
        try:
            # Validate inputs
            self._validate_username(username)
            self._validate_password(password)
            
            # Hash password
            hashed_password = self._hash_password(password)
            
            # Create user in database
            user_id = self._db.create_user(username, hashed_password, email)
            
            logger_manager.log_operation(
                'REGISTER_USER',
                'SUCCESS',
                {'username': username, 'user_id': user_id}
            )
            
            return user_id
            
        except InvalidInputError:
            raise
        except Exception as e:
            if 'UNIQUE constraint failed' in str(e):
                raise DuplicateUserError(username)
            logger_manager.log_error(e, {'operation': 'register_user'})
            raise
    
    def authenticate_user(self, username: str, password: str) -> dict:
        """
        Authenticate user credentials
        
        Args:
            username: Username
            password: Plain text password
        
        Returns:
            dict: User info if successful
        
        Raises:
            AuthenticationError: If authentication fails
        """
        try:
            # Get user from database
            user_row = self._db.get_user_by_username(username)
            
            if not user_row:
                raise UserNotFoundError(username)
            
            user_id, db_username, db_password, email, created_at = user_row
            
            # Verify password
            hashed_password = self._hash_password(password)
            
            if hashed_password != db_password:
                raise AuthenticationError("Invalid username or password")
            
            logger_manager.log_operation(
                'LOGIN',
                'SUCCESS',
                {'username': username, 'user_id': user_id}
            )
            
            return {
                'user_id': user_id,
                'username': db_username,
                'email': email
            }
            
        except (UserNotFoundError, AuthenticationError):
            logger_manager.log_operation(
                'LOGIN',
                'FAILED',
                {'username': username, 'reason': 'Invalid credentials'}
            )
            raise
        except Exception as e:
            logger_manager.log_error(e, {'operation': 'authenticate_user'})
            raise AuthenticationError("Authentication failed")
    
    def get_user_info(self, user_id: int) -> dict:
        """Get user information by ID"""
        try:
            user_row = self._db.get_user_by_id(user_id)
            
            if not user_row:
                return None
            
            user_id, username, password, email, created_at = user_row
            
            return {
                'user_id': user_id,
                'username': username,
                'email': email,
                'created_at': created_at
            }
            
        except Exception as e:
            logger_manager.log_error(e, {'operation': 'get_user_info'})
            return None
    
    def _hash_password(self, password: str) -> str:
        """
        Hash password using SHA256
        
        Note: In production, use bcrypt or Argon2
        """
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _validate_username(self, username: str):
        """Validate username"""
        if not username or not isinstance(username, str):
            raise InvalidInputError('username', 'Username cannot be empty')
        
        if len(username.strip()) < 3:
            raise InvalidInputError('username', 'Username must be at least 3 characters')
        
        if len(username) > 50:
            raise InvalidInputError('username', 'Username must be less than 50 characters')
        
        if not username.replace('_', '').isalnum():
            raise InvalidInputError('username', 'Username can only contain letters, numbers, and underscores')
    
    def _validate_password(self, password: str):
        """Validate password"""
        if not password or not isinstance(password, str):
            raise InvalidInputError('password', 'Password cannot be empty')
        
        if len(password) < 6:
            raise InvalidInputError('password', 'Password must be at least 6 characters')
        
        if len(password) > 100:
            raise InvalidInputError('password', 'Password must be less than 100 characters')
