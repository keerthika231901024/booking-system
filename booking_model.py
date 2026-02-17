"""
Booking Model Class
Represents a single booking entity with all its attributes
"""

from datetime import datetime
import random
import string


class Booking:
    """
    Booking model class representing a single booking
    
    Attributes:
        booking_id (str): Unique booking identifier
        customer_name (str): Name of the customer
        service_name (str): Name of the event/service
        created_at (datetime): Timestamp when booking was created
        status (str): Current status of booking (ACTIVE/CANCELLED)
    """
    
    # Class variable to track all booking IDs (prevents duplicates)
    _existing_ids = set()
    
    def __init__(self, customer_name, service_name, booking_id=None):
        """
        Initialize a new booking instance
        
        Args:
            customer_name (str): Customer's name
            service_name (str): Service/Event name
            booking_id (str, optional): Pre-defined booking ID
        """
        self.booking_id = booking_id or self._generate_unique_id()
        self.customer_name = customer_name
        self.service_name = service_name
        self.created_at = datetime.now()
        self.status = 'ACTIVE'
        
        # Add to existing IDs set
        Booking._existing_ids.add(self.booking_id)
    
    @staticmethod
    def _generate_unique_id():
        """
        Generate a unique booking ID using random alphanumeric characters
        Format: BK-XXXXXX (e.g., BK-A7F3K9)
        
        Returns:
            str: Unique booking ID
        """
        from database_manager import DatabaseManager
        
        # Get database instance to check uniqueness
        db = DatabaseManager()
        
        max_attempts = 100
        for _ in range(max_attempts):
            # Generate random 6-character alphanumeric string
            random_part = ''.join(random.choices(
                string.ascii_uppercase + string.digits, 
                k=6
            ))
            booking_id = f"BK-{random_part}"
            
            # Check uniqueness in both memory and database
            if booking_id not in Booking._existing_ids and not db.booking_id_exists(booking_id):
                return booking_id
        
        # Fallback: use timestamp if can't generate unique ID
        import time
        return f"BK-{int(time.time() * 1000) % 1000000:06d}"
    
    def cancel(self):
        """Cancel the booking by updating its status"""
        self.status = 'CANCELLED'
    
    def is_active(self):
        """Check if booking is currently active"""
        return self.status == 'ACTIVE'
    
    def to_dict(self):
        """
        Convert booking object to dictionary representation
        
        Returns:
            dict: Dictionary containing all booking attributes
        """
        return {
            'booking_id': self.booking_id,
            'customer_name': self.customer_name,
            'service_name': self.service_name,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'status': self.status
        }
    
    def __str__(self):
        """String representation of booking for display"""
        return (
            f"Booking ID: {self.booking_id} | "
            f"Customer: {self.customer_name} | "
            f"Service: {self.service_name} | "
            f"Status: {self.status} | "
            f"Created: {self.created_at.strftime('%Y-%m-%d %H:%M:%S')}"
        )
    
    def __repr__(self):
        """Developer-friendly representation"""
        return f"Booking(id={self.booking_id}, customer={self.customer_name}, status={self.status})"
