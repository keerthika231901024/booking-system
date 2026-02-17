"""
Booking Management System - Flask Web Application
Full-stack web application with professional error handling and logging

Author: Senior Full-Stack Python Developer
Purpose: Technical Assessment for Internship
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from datetime import datetime
from functools import wraps
import os

# Import existing backend modules
from booking_manager import BookingManager
from auth_manager import AuthManager
from order_manager import OrderManager
from custom_exceptions import (
    BookingException,
    BookingNotFoundError,
    InvalidInputError,
    BookingOperationError,
    AuthenticationError,
    UserNotFoundError,
    DuplicateUserError,
    BookNotFoundError,
    InsufficientStockError,
    OrderCreationError
)
from logger_config import logger_manager


# Initialize Flask application
app = Flask(__name__)

# Configuration - Use environment variables for production
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production-2026')

# Initialize managers (singleton pattern)
booking_manager = BookingManager()
auth_manager = AuthManager()
order_manager = OrderManager()
logger = logger_manager.get_logger()

# Log startup
logger.info('='*60)
logger.info('Flask Booking Management System Initializing')
logger.info(f'Environment: {"Production" if os.environ.get("FLASK_ENV") == "production" else "Development"}')
logger.info('='*60)


# ==================== AUTHENTICATION DECORATOR ====================

def login_required(f):
    """Decorator to require user login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    logger.warning(f'404 error: {request.url}')
    return render_template('error.html', 
                         error_code=404,
                         error_message='Page not found'), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    logger.error(f'500 error: {str(e)}')
    return render_template('error.html',
                         error_code=500,
                         error_message='Internal server error'), 500


def handle_booking_exception(exception, redirect_url='index'):
    """
    Centralized exception handler for booking operations
    Provides consistent error handling across all routes
    
    Args:
        exception: The exception instance
        redirect_url: Where to redirect after showing error
    
    Returns:
        Redirect response with error flash message
    """
    # Log the error
    logger_manager.log_error(exception, {'route': request.endpoint})
    
    # Get standardized error dictionary
    if isinstance(exception, BookingException):
        error_dict = exception.to_dict()
        error_message = f"{error_dict['error_type']}: {error_dict['message']}"
    else:
        error_message = f"Error: {str(exception)}"
    
    # Flash error message to user
    flash(error_message, 'error')
    
    return redirect(url_for(redirect_url))


# ==================== ROUTES ====================

@app.route('/health')
def health_check():
    """
    Health check endpoint for monitoring
    Used by cloud platforms to verify app is running
    """
    return jsonify({
        'status': 'healthy',
        'service': 'Booking Management System',
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/')
def index():
    """Home page with statistics and navigation"""
    try:
        # Get booking statistics
        stats = booking_manager.get_statistics()
        
        logger.info('Home page accessed')
        
        return render_template('index.html', stats=stats)
    
    except Exception as e:
        logger.error(f'Error loading home page: {str(e)}')
        flash('Error loading dashboard', 'error')
        return render_template('index.html', stats={
            'total_bookings': 0,
            'active_bookings': 0,
            'cancelled_bookings': 0
        })


@app.route('/create', methods=['GET', 'POST'])
def create_booking():
    """Create new booking page"""
    if request.method == 'POST':
        try:
            # Get form data
            customer_name = request.form.get('customer_name', '').strip()
            service_name = request.form.get('service_name', '').strip()
            
            # Create booking (will raise exceptions if validation fails)
            booking = booking_manager.create_booking(customer_name, service_name)
            
            # Success message
            flash(f'Booking created successfully! Booking ID: {booking.booking_id}', 'success')
            
            logger.info(f'Booking created via web: {booking.booking_id}')
            
            return redirect(url_for('view_bookings'))
        
        except InvalidInputError as e:
            return handle_booking_exception(e, 'create_booking')
        except BookingOperationError as e:
            return handle_booking_exception(e, 'create_booking')
        except BookingException as e:
            return handle_booking_exception(e, 'create_booking')
        except Exception as e:
            logger.error(f'Unexpected error in create_booking: {str(e)}')
            flash('An unexpected error occurred', 'error')
            return redirect(url_for('create_booking'))
    
    # GET request - show form
    return render_template('create_booking.html')


@app.route('/bookings')
def view_bookings():
    """View all bookings page"""
    try:
        # Get filter from query parameter
        status_filter = request.args.get('status', None)
        
        # Get bookings using generator (converted to list for template)
        if status_filter:
            bookings_generator = booking_manager.get_all_bookings(status_filter=status_filter)
        else:
            bookings_generator = booking_manager.get_all_bookings()
        
        # Convert generator to list for template rendering
        bookings = list(bookings_generator)
        
        logger.info(f'Bookings page accessed, filter: {status_filter}')
        
        return render_template('view_bookings.html', 
                             bookings=bookings,
                             status_filter=status_filter)
    
    except BookingOperationError as e:
        return handle_booking_exception(e, 'index')
    except Exception as e:
        logger.error(f'Error viewing bookings: {str(e)}')
        flash('Error loading bookings', 'error')
        return redirect(url_for('index'))


@app.route('/search', methods=['GET', 'POST'])
def search_booking():
    """Search booking by ID"""
    booking = None
    
    if request.method == 'POST':
        try:
            booking_id = request.form.get('booking_id', '').strip()
            
            # Search for booking
            booking = booking_manager.get_booking(booking_id)
            
            logger.info(f'Booking search: {booking_id} - Found')
        
        except BookingNotFoundError as e:
            return handle_booking_exception(e, 'search_booking')
        except InvalidInputError as e:
            return handle_booking_exception(e, 'search_booking')
        except Exception as e:
            logger.error(f'Error searching booking: {str(e)}')
            flash('Error searching for booking', 'error')
    
    return render_template('search_booking.html', booking=booking)


@app.route('/cancel', methods=['GET', 'POST'])
def cancel_booking():
    """Cancel booking page"""
    if request.method == 'POST':
        try:
            booking_id = request.form.get('booking_id', '').strip()
            
            # Cancel the booking
            booking = booking_manager.cancel_booking(booking_id)
            
            # Success message
            flash(f'Booking {booking.booking_id} cancelled successfully!', 'success')
            
            logger.info(f'Booking cancelled via web: {booking_id}')
            
            return redirect(url_for('view_bookings'))
        
        except BookingNotFoundError as e:
            return handle_booking_exception(e, 'cancel_booking')
        except InvalidInputError as e:
            return handle_booking_exception(e, 'cancel_booking')
        except BookingOperationError as e:
            return handle_booking_exception(e, 'cancel_booking')
        except Exception as e:
            logger.error(f'Unexpected error in cancel_booking: {str(e)}')
            flash('An unexpected error occurred', 'error')
            return redirect(url_for('cancel_booking'))
    
    # GET request - show form
    return render_template('cancel_booking.html')


@app.route('/statistics')
def statistics():
    """View detailed statistics page"""
    try:
        stats = booking_manager.get_statistics()
        
        # Get all bookings for detailed stats
        all_bookings = list(booking_manager.get_all_bookings())
        
        logger.info('Statistics page accessed')
        
        return render_template('statistics.html', 
                             stats=stats,
                             bookings=all_bookings)
    
    except Exception as e:
        logger.error(f'Error loading statistics: {str(e)}')
        flash('Error loading statistics', 'error')
        return redirect(url_for('index'))


# ==================== API ENDPOINTS (AJAX) ====================

@app.route('/api/bookings')
def api_get_bookings():
    """API endpoint to get all bookings as JSON"""
    try:
        status_filter = request.args.get('status', None)
        bookings_generator = booking_manager.get_all_bookings(status_filter=status_filter)
        
        # Convert bookings to dict list
        bookings_list = [booking.to_dict() for booking in bookings_generator]
        
        return jsonify({
            'success': True,
            'count': len(bookings_list),
            'bookings': bookings_list
        })
    
    except Exception as e:
        logger.error(f'API error: {str(e)}')
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/booking/<booking_id>')
def api_get_booking(booking_id):
    """API endpoint to get specific booking by ID"""
    try:
        booking = booking_manager.get_booking(booking_id)
        
        return jsonify({
            'success': True,
            'booking': booking.to_dict()
        })
    
    except BookingNotFoundError as e:
        return jsonify({
            'success': False,
            'error': e.to_dict()
        }), 404
    except Exception as e:
        logger.error(f'API error: {str(e)}')
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ==================== TEMPLATE FILTERS ====================

@app.template_filter('datetime_format')
def datetime_format(value, format='%Y-%m-%d %H:%M:%S'):
    """Custom Jinja2 filter for datetime formatting"""
    if isinstance(value, str):
        return value
    return value.strftime(format)


# ==================== AUTHENTICATION ROUTES ====================

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if request.method == 'POST':
        try:
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '').strip()
            email = request.form.get('email', '').strip()
            
            # Register user
            user_id = auth_manager.register_user(username, password, email)
            
            flash('Registration successful! Please login.', 'success')
            logger.info(f'New user registered: {username} (ID: {user_id})')
            
            return redirect(url_for('login'))
        
        except DuplicateUserError as e:
            flash('Username already exists. Please choose another.', 'error')
            return render_template('register.html')
        except InvalidInputError as e:
            flash(f'Validation error: {e.message}', 'error')
            return render_template('register.html')
        except Exception as e:
            logger.error(f'Registration error: {str(e)}')
            flash('Registration failed. Please try again.', 'error')
            return render_template('register.html')
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if request.method == 'POST':
        try:
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '').strip()
            
            # Authenticate user
            user_info = auth_manager.authenticate_user(username, password)
            
            # Store user info in session
            session['user_id'] = user_info['user_id']
            session['username'] = user_info['username']
            
            flash(f'Welcome back, {user_info["username"]}!', 'success')
            logger.info(f'User logged in: {username}')
            
            return redirect(url_for('index'))
        
        except (UserNotFoundError, AuthenticationError) as e:
            flash('Invalid username or password', 'error')
            return render_template('login.html')
        except Exception as e:
            logger.error(f'Login error: {str(e)}')
            flash('Login failed. Please try again.', 'error')
            return render_template('login.html')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout user"""
    username = session.get('username', 'Unknown')
    session.clear()
    
    flash('You have been logged out successfully', 'info')
    logger.info(f'User logged out: {username}')
    
    return redirect(url_for('login'))


# ==================== BOOK STORE ROUTES ====================

@app.route('/store')
@login_required
def store():
    """Book store page - browse all books"""
    try:
        books = order_manager.get_all_books()
        
        logger.info(f'Store accessed by user: {session.get("username")}')
        
        return render_template('store.html', books=books)
    
    except Exception as e:
        logger.error(f'Error loading store: {str(e)}')
        flash('Error loading books. Please try again.', 'error')
        return render_template('store.html', books=[])


@app.route('/buy/<int:book_id>', methods=['POST'])
@login_required
def buy_book(book_id):
    """Purchase a book"""
    try:
        user_id = session.get('user_id')
        
        # Create order
        order_info = order_manager.create_order(user_id, book_id)
        
        flash(f'Purchase successful! Order ID: {order_info["order_id"]}', 'success')
        logger.info(f'Order created: {order_info["order_id"]} by user {session.get("username")}')
        
        return redirect(url_for('my_orders'))
    
    except BookNotFoundError as e:
        flash('Book not found', 'error')
        return redirect(url_for('store'))
    except InsufficientStockError as e:
        flash(f'Sorry, {e.message} is out of stock', 'error')
        return redirect(url_for('store'))
    except OrderCreationError as e:
        flash('Order creation failed. Please try again.', 'error')
        return redirect(url_for('store'))
    except Exception as e:
        logger.error(f'Purchase error: {str(e)}')
        flash('Purchase failed. Please try again.', 'error')
        return redirect(url_for('store'))


@app.route('/my-orders')
@login_required
def my_orders():
    """View user's order history"""
    try:
        user_id = session.get('user_id')
        orders = order_manager.get_user_orders(user_id)
        order_count = order_manager.get_order_count(user_id)
        
        logger.info(f'Orders viewed by user: {session.get("username")}')
        
        return render_template('my_orders.html', 
                             orders=orders, 
                             order_count=order_count)
    
    except Exception as e:
        logger.error(f'Error loading orders: {str(e)}')
        flash('Error loading orders. Please try again.', 'error')
        return render_template('my_orders.html', orders=[], order_count=0)


# ==================== MAIN APPLICATION ====================

if __name__ == '__main__':
    """
    Run the Flask server
    - Development: Uses Flask dev server with debug mode
    - Production: Use Gunicorn (see Procfile)
    """
    # Get port from environment variable (for cloud deployment)
    port = int(os.environ.get('PORT', 5000))
    
    # Check if running in production
    is_production = os.environ.get('FLASK_ENV') == 'production'
    
    if not is_production:
        print("\n" + "="*60)
        print("🚀 BOOKING MANAGEMENT SYSTEM - WEB APPLICATION")
        print("="*60)
        print(f"📍 Server running on: http://127.0.0.1:{port}")
        print("📁 Logs stored in: logs/")
        print("⚡ Press CTRL+C to stop the server")
        print("="*60 + "\n")
    
    # Run Flask server
    # Production deployments use Gunicorn (not this)
    app.run(
        debug=not is_production,
        host='0.0.0.0',  # Listen on all interfaces for cloud deployment
        port=port,
        use_reloader=not is_production
    )
