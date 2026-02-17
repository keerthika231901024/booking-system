"""
Database Manager Module
Handles all database operations with SQLite for persistent storage
"""

import sqlite3
from datetime import datetime
from typing import List, Optional, Tuple
import os
from logger_config import logger_manager


class DatabaseManager:
    """
    Manages SQLite database operations for booking system
    Provides persistent storage with proper error handling
    """
    
    def __init__(self, db_name: str = "bookings.db"):
        """
        Initialize database manager and create tables
        
        Args:
            db_name: Name of the SQLite database file
        """
        self.db_name = db_name
        self.logger = logger_manager.get_logger()
        self._initialize_database()
    
    def _initialize_database(self):
        """Create database and tables if they don't exist"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            # Create bookings table with proper schema
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS bookings (
                    booking_id TEXT PRIMARY KEY,
                    customer_name TEXT NOT NULL,
                    service_name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'ACTIVE'
                )
            ''')
            
            # Create users table for authentication
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    email TEXT,
                    created_at TEXT NOT NULL
                )
            ''')
            
            # Create books table for e-commerce
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS books (
                    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    price REAL NOT NULL,
                    description TEXT,
                    stock INTEGER DEFAULT 10,
                    created_at TEXT NOT NULL
                )
            ''')
            
            # Create orders table for purchases
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    book_id INTEGER NOT NULL,
                    book_title TEXT NOT NULL,
                    price REAL NOT NULL,
                    order_date TEXT NOT NULL,
                    status TEXT DEFAULT 'COMPLETED',
                    FOREIGN KEY (user_id) REFERENCES users(user_id),
                    FOREIGN KEY (book_id) REFERENCES books(book_id)
                )
            ''')
            
            # Insert sample books if table is empty
            cursor.execute('SELECT COUNT(*) FROM books')
            if cursor.fetchone()[0] == 0:
                self._insert_sample_books(cursor)
            
            conn.commit()
            conn.close()
            
            self.logger.info(f'Database initialized: {self.db_name}')
            
        except sqlite3.Error as e:
            self.logger.error(f'Database initialization error: {str(e)}')
            raise
    
    def _get_connection(self) -> sqlite3.Connection:
        """
        Get database connection with row factory
        
        Returns:
            sqlite3.Connection: Database connection object
        """
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row  # Access columns by name
        return conn
    
    def insert_booking(self, booking_id: str, customer_name: str, 
                       service_name: str, created_at: str, status: str = 'ACTIVE') -> bool:
        """
        Insert a new booking into the database
        
        Args:
            booking_id: Unique booking identifier
            customer_name: Customer's name
            service_name: Service/Event name
            created_at: Timestamp of creation
            status: Booking status (ACTIVE/CANCELLED)
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO bookings (booking_id, customer_name, service_name, created_at, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (booking_id, customer_name, service_name, created_at, status))
            
            conn.commit()
            conn.close()
            
            self.logger.info(f'Booking inserted into database: {booking_id}')
            return True
            
        except sqlite3.IntegrityError as e:
            self.logger.error(f'Duplicate booking ID: {booking_id}')
            raise
        except sqlite3.Error as e:
            self.logger.error(f'Database insert error: {str(e)}')
            return False
    
    def get_booking(self, booking_id: str) -> Optional[Tuple]:
        """
        Retrieve a booking by ID
        
        Args:
            booking_id: The booking ID to search for
        
        Returns:
            Tuple: Booking data or None if not found
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT booking_id, customer_name, service_name, created_at, status
                FROM bookings
                WHERE booking_id = ?
            ''', (booking_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return tuple(row)
            return None
            
        except sqlite3.Error as e:
            self.logger.error(f'Database query error: {str(e)}')
            return None
    
    def get_all_bookings(self, status_filter: Optional[str] = None) -> List[Tuple]:
        """
        Retrieve all bookings with optional status filter
        
        Args:
            status_filter: Filter by status (ACTIVE/CANCELLED) or None for all
        
        Returns:
            List[Tuple]: List of booking tuples
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if status_filter:
                cursor.execute('''
                    SELECT booking_id, customer_name, service_name, created_at, status
                    FROM bookings
                    WHERE status = ?
                    ORDER BY created_at DESC
                ''', (status_filter,))
            else:
                cursor.execute('''
                    SELECT booking_id, customer_name, service_name, created_at, status
                    FROM bookings
                    ORDER BY created_at DESC
                ''')
            
            rows = cursor.fetchall()
            conn.close()
            
            return [tuple(row) for row in rows]
            
        except sqlite3.Error as e:
            self.logger.error(f'Database query error: {str(e)}')
            return []
    
    def update_booking_status(self, booking_id: str, status: str) -> bool:
        """
        Update the status of a booking
        
        Args:
            booking_id: The booking ID to update
            status: New status (ACTIVE/CANCELLED)
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE bookings
                SET status = ?
                WHERE booking_id = ?
            ''', (status, booking_id))
            
            rows_affected = cursor.rowcount
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                self.logger.info(f'Booking status updated: {booking_id} -> {status}')
                return True
            return False
            
        except sqlite3.Error as e:
            self.logger.error(f'Database update error: {str(e)}')
            return False
    
    def delete_booking(self, booking_id: str) -> bool:
        """
        Delete a booking from database (use with caution)
        
        Args:
            booking_id: The booking ID to delete
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM bookings
                WHERE booking_id = ?
            ''', (booking_id,))
            
            rows_affected = cursor.rowcount
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                self.logger.info(f'Booking deleted from database: {booking_id}')
                return True
            return False
            
        except sqlite3.Error as e:
            self.logger.error(f'Database delete error: {str(e)}')
            return False
    
    def get_booking_count(self, status_filter: Optional[str] = None) -> int:
        """
        Get count of bookings with optional status filter
        
        Args:
            status_filter: Filter by status or None for all
        
        Returns:
            int: Number of bookings
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            if status_filter:
                cursor.execute('''
                    SELECT COUNT(*) FROM bookings WHERE status = ?
                ''', (status_filter,))
            else:
                cursor.execute('''
                    SELECT COUNT(*) FROM bookings
                ''')
            
            count = cursor.fetchone()[0]
            conn.close()
            
            return count
            
        except sqlite3.Error as e:
            self.logger.error(f'Database count error: {str(e)}')
            return 0
    
    def booking_id_exists(self, booking_id: str) -> bool:
        """
        Check if a booking ID already exists in database
        
        Args:
            booking_id: The booking ID to check
        
        Returns:
            bool: True if exists, False otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 1 FROM bookings WHERE booking_id = ? LIMIT 1
            ''', (booking_id,))
            
            exists = cursor.fetchone() is not None
            conn.close()
            
            return exists
            
        except sqlite3.Error as e:
            self.logger.error(f'Database check error: {str(e)}')
            return False
    
    def close(self):
        """Close any open database connections (cleanup)"""
        self.logger.info('Database manager closed')
    
    def _insert_sample_books(self, cursor):
        """Insert sample books into database"""
        from datetime import datetime
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        sample_books = [
            ('Python Programming: From Beginner to Pro', 'John Smith', 29.99, 'Complete guide to Python programming', 15, now),
            ('Data Structures and Algorithms', 'Jane Doe', 39.99, 'Master DSA concepts with Python', 20, now),
            ('Web Development with Flask', 'Mike Johnson', 34.99, 'Build modern web applications', 12, now),
            ('Machine Learning Basics', 'Sarah Williams', 49.99, 'Introduction to ML and AI', 10, now),
            ('Database Design Fundamentals', 'Robert Brown', 27.99, 'Learn database design patterns', 18, now),
            ('Clean Code Principles', 'Emily Davis', 32.99, 'Write maintainable code', 14, now),
            ('Advanced Python Techniques', 'David Wilson', 44.99, 'Expert-level Python programming', 8, now),
            ('REST API Development', 'Lisa Anderson', 36.99, 'Build scalable APIs', 11, now)
        ]
        
        cursor.executemany('''
            INSERT INTO books (title, author, price, description, stock, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', sample_books)
        
        self.logger.info('Sample books inserted into database')
    
    # ==================== USER OPERATIONS ====================
    
    def create_user(self, username: str, password: str, email: str = None) -> int:
        """Create new user account"""
        try:
            from datetime import datetime
            conn = self._get_connection()
            cursor = conn.cursor()
            
            created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            cursor.execute('''
                INSERT INTO users (username, password, email, created_at)
                VALUES (?, ?, ?, ?)
            ''', (username, password, email, created_at))
            
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            self.logger.info(f'User created: {username} (ID: {user_id})')
            return user_id
            
        except sqlite3.IntegrityError as e:
            self.logger.error(f'Duplicate username: {username}')
            raise
        except sqlite3.Error as e:
            self.logger.error(f'Database error creating user: {str(e)}')
            raise
    
    def get_user_by_username(self, username: str):
        """Get user by username"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT user_id, username, password, email, created_at
                FROM users
                WHERE username = ?
            ''', (username,))
            
            row = cursor.fetchone()
            conn.close()
            
            return tuple(row) if row else None
            
        except sqlite3.Error as e:
            self.logger.error(f'Database error getting user: {str(e)}')
            return None
    
    def get_user_by_id(self, user_id: int):
        """Get user by ID"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT user_id, username, password, email, created_at
                FROM users
                WHERE user_id = ?
            ''', (user_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            return tuple(row) if row else None
            
        except sqlite3.Error as e:
            self.logger.error(f'Database error getting user: {str(e)}')
            return None
    
    # ==================== BOOK OPERATIONS ====================
    
    def get_all_books(self):
        """Get all books from database"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT book_id, title, author, price, description, stock, created_at
                FROM books
                ORDER BY title
            ''')
            
            rows = cursor.fetchall()
            conn.close()
            
            return [tuple(row) for row in rows]
            
        except sqlite3.Error as e:
            self.logger.error(f'Database error getting books: {str(e)}')
            return []
    
    def get_book_by_id(self, book_id: int):
        """Get book by ID"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT book_id, title, author, price, description, stock, created_at
                FROM books
                WHERE book_id = ?
            ''', (book_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            return tuple(row) if row else None
            
        except sqlite3.Error as e:
            self.logger.error(f'Database error getting book: {str(e)}')
            return None
    
    def update_book_stock(self, book_id: int, quantity: int) -> bool:
        """Update book stock after purchase"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE books
                SET stock = stock - ?
                WHERE book_id = ? AND stock >= ?
            ''', (quantity, book_id, quantity))
            
            rows_affected = cursor.rowcount
            conn.commit()
            conn.close()
            
            if rows_affected > 0:
                self.logger.info(f'Book stock updated: Book ID {book_id}, Quantity: {quantity}')
                return True
            return False
            
        except sqlite3.Error as e:
            self.logger.error(f'Database error updating stock: {str(e)}')
            return False
    
    # ==================== ORDER OPERATIONS ====================
    
    def create_order(self, order_id: str, user_id: int, book_id: int, 
                    book_title: str, price: float, order_date: str) -> bool:
        """Create new order"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO orders (order_id, user_id, book_id, book_title, price, order_date, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (order_id, user_id, book_id, book_title, price, order_date, 'COMPLETED'))
            
            conn.commit()
            conn.close()
            
            self.logger.info(f'Order created: {order_id}')
            return True
            
        except sqlite3.Error as e:
            self.logger.error(f'Database error creating order: {str(e)}')
            return False
    
    def get_user_orders(self, user_id: int):
        """Get all orders for a user"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT order_id, book_title, price, order_date, status
                FROM orders
                WHERE user_id = ?
                ORDER BY order_date DESC
            ''', (user_id,))
            
            rows = cursor.fetchall()
            conn.close()
            
            return [tuple(row) for row in rows]
            
        except sqlite3.Error as e:
            self.logger.error(f'Database error getting orders: {str(e)}')
            return []
    
    def get_order_count(self, user_id: int) -> int:
        """Get count of orders for a user"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT COUNT(*) FROM orders WHERE user_id = ?
            ''', (user_id,))
            
            count = cursor.fetchone()[0]
            conn.close()
            
            return count
            
        except sqlite3.Error as e:
            self.logger.error(f'Database error counting orders: {str(e)}')
            return 0
