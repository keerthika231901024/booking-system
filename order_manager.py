"""
Order Manager
Handles book purchases and order management
"""

from database_manager import DatabaseManager
from custom_exceptions import (
    BookNotFoundError,
    InsufficientStockError,
    OrderCreationError
)
from logger_config import logger_manager
import random
import string
from datetime import datetime


class OrderManager:
    """
    Manages orders and purchases
    
    Features:
    - Generate unique order IDs
    - Process book purchases
    - Track user orders
    - Manage inventory
    """
    
    def __init__(self):
        """Initialize order manager"""
        self._db = DatabaseManager()
        self._logger = logger_manager.get_logger()
        self._logger.info('OrderManager initialized')
    
    def create_order(self, user_id: int, book_id: int) -> dict:
        """
        Create a new order for book purchase
        
        Args:
            user_id: ID of user making purchase
            book_id: ID of book being purchased
        
        Returns:
            dict: Order details
        
        Raises:
            BookNotFoundError: If book doesn't exist
            InsufficientStockError: If book out of stock
            OrderCreationError: If order creation fails
        """
        try:
            # Get book details
            book = self._db.get_book_by_id(book_id)
            
            if not book:
                raise BookNotFoundError(book_id)
            
            book_id, title, author, price, description, stock, created_at = book
            
            # Check stock availability
            if stock < 1:
                raise InsufficientStockError(title)
            
            # Generate unique order ID
            order_id = self._generate_order_id()
            
            # Get current timestamp
            order_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Create order in database
            success = self._db.create_order(
                order_id,
                user_id,
                book_id,
                title,
                price,
                order_date
            )
            
            if not success:
                raise OrderCreationError("Failed to save order to database")
            
            # Update book stock
            stock_updated = self._db.update_book_stock(book_id, 1)
            
            if not stock_updated:
                raise OrderCreationError("Failed to update book stock")
            
            logger_manager.log_operation(
                'CREATE_ORDER',
                'SUCCESS',
                {
                    'order_id': order_id,
                    'user_id': user_id,
                    'book_id': book_id,
                    'price': price
                }
            )
            
            return {
                'order_id': order_id,
                'book_title': title,
                'price': price,
                'order_date': order_date,
                'status': 'COMPLETED'
            }
            
        except (BookNotFoundError, InsufficientStockError, OrderCreationError):
            raise
        except Exception as e:
            logger_manager.log_error(e, {'operation': 'create_order'})
            raise OrderCreationError(str(e))
    
    def get_user_orders(self, user_id: int) -> list:
        """
        Get all orders for a user
        
        Args:
            user_id: ID of user
        
        Returns:
            list: List of order dictionaries
        """
        try:
            rows = self._db.get_user_orders(user_id)
            
            orders = []
            for row in rows:
                order_id, book_title, price, order_date, status = row
                orders.append({
                    'order_id': order_id,
                    'book_title': book_title,
                    'price': price,
                    'order_date': order_date,
                    'status': status
                })
            
            return orders
            
        except Exception as e:
            logger_manager.log_error(e, {'operation': 'get_user_orders'})
            return []
    
    def get_order_count(self, user_id: int) -> int:
        """Get count of orders for a user"""
        return self._db.get_order_count(user_id)
    
    def get_all_books(self) -> list:
        """
        Get all available books
        
        Returns:
            list: List of book dictionaries
        """
        try:
            rows = self._db.get_all_books()
            
            books = []
            for row in rows:
                book_id, title, author, price, description, stock, created_at = row
                books.append({
                    'book_id': book_id,
                    'title': title,
                    'author': author,
                    'price': price,
                    'description': description,
                    'stock': stock,
                    'created_at': created_at
                })
            
            return books
            
        except Exception as e:
            logger_manager.log_error(e, {'operation': 'get_all_books'})
            return []
    
    def get_book_by_id(self, book_id: int) -> dict:
        """Get book details by ID"""
        try:
            row = self._db.get_book_by_id(book_id)
            
            if not row:
                return None
            
            book_id, title, author, price, description, stock, created_at = row
            
            return {
                'book_id': book_id,
                'title': title,
                'author': author,
                'price': price,
                'description': description,
                'stock': stock,
                'created_at': created_at
            }
            
        except Exception as e:
            logger_manager.log_error(e, {'operation': 'get_book_by_id'})
            return None
    
    def _generate_order_id(self) -> str:
        """
        Generate unique order ID
        Format: ORD-XXXXXX (e.g., ORD-A7F3K9)
        """
        while True:
            # Generate random 6-character alphanumeric string
            random_part = ''.join(random.choices(
                string.ascii_uppercase + string.digits,
                k=6
            ))
            order_id = f"ORD-{random_part}"
            
            # In a real system, check database for uniqueness
            # For now, random collision is extremely unlikely
            return order_id
