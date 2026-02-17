# 🎫 Booking Management System & Book Store

**Full-Stack E-Commerce Web Application with Authentication**

A professional Python Flask application demonstrating:
- **User Authentication** (Registration, Login, Logout)
- **Booking Management System** (CRUD operations)
- **E-Commerce Book Store** (Product catalog, purchases, order tracking)
- **SQLite Database** (Users, Books, Bookings, Orders)
- **Object-Oriented Programming** (Clean architecture, separation of concerns)
- **Exception Handling** (Custom exception hierarchy)
- **Logging System** (File-based with timestamps)
- **Professional UI** (Responsive HTML/CSS design)

---

## 🎯 Project Features

### 1. Authentication System
- **User Registration**: Create new accounts with validation
- **User Login**: Session-based authentication
- **Password Security**: SHA-256 hashing (demo purposes)
- **Session Management**: Flask sessions for user tracking
- **Login Protection**: Decorator-based route protection

### 2. Book Store
- **Product Catalog**: 8 pre-loaded technical books
- **Dynamic Inventory**: Real-time stock tracking
- **Purchase System**: One-click buy functionality
- **Order Management**: Track all purchases
- **Order History**: View past orders with details

### 3. Booking Management
- **Create Bookings**: Service appointment scheduling
- **View All Bookings**: List with status filters
- **Search Bookings**: Find by ID
- **Cancel Bookings**: Change status to cancelled
- **Statistics Dashboard**: Analytics and insights

---

## 📁 Project Structure

```
placementsample/
│
├── app.py                      # Flask application with routes
├── auth_manager.py             # Authentication logic
├── order_manager.py            # Order processing and book management
├── booking_manager.py          # Booking business logic
├── booking_model.py            # Booking data model
├── database_manager.py         # SQLite database operations
├── custom_exceptions.py        # Exception hierarchy
├── logger_config.py            # Logging configuration
├── requirements.txt            # Python dependencies
│
├── templates/                  # HTML templates (Jinja2)
│   ├── base.html              # Base template with navigation
│   ├── index.html             # Dashboard
│   ├── register.html          # User registration
│   ├── login.html             # User login
│   ├── store.html             # Book catalog
│   ├── my_orders.html         # Order history
│   ├── create_booking.html    # Create booking form
│   ├── view_bookings.html     # Booking list
│   ├── search_booking.html    # Search interface
│   ├── cancel_booking.html    # Cancel interface
│   ├── statistics.html        # Analytics page
│   └── error.html             # Error display
│
├── static/                     # Static files
│   └── style.css              # Professional CSS styling
│
├── logs/                       # Application logs (auto-generated)
│   └── booking_system_*.log
│
└── bookings.db                # SQLite database (auto-generated)
```

---

## 🗄️ Database Schema

### Tables

**1. users**
- `user_id` (INTEGER PRIMARY KEY)
- `username` (TEXT UNIQUE)
- `password` (TEXT) - SHA-256 hashed
- `email` (TEXT)
- `created_at` (TIMESTAMP)

**2. books**
- `book_id` (INTEGER PRIMARY KEY)
- `title` (TEXT)
- `author` (TEXT)
- `price` (REAL)
- `description` (TEXT)
- `stock` (INTEGER)
- `created_at` (TIMESTAMP)

**3. orders**
- `order_id` (TEXT PRIMARY KEY) - Format: ORD-XXXXXX
- `user_id` (INTEGER FOREIGN KEY)
- `book_id` (INTEGER FOREIGN KEY)
- `book_title` (TEXT)
- `price` (REAL)
- `order_date` (TIMESTAMP)
- `status` (TEXT) - Default: 'COMPLETED'

**4. bookings**
- `booking_id` (TEXT PRIMARY KEY)
- `customer_name` (TEXT)
- `service_name` (TEXT)
- `created_at` (TIMESTAMP)
- `status` (TEXT) - 'ACTIVE' or 'CANCELLED'

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Installation Steps

1. **Clone/Download Project**
   ```bash
   cd placementsample
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Application**
   ```bash
   python app.py
   ```

4. **Access Application**
   - Open browser: http://127.0.0.1:5000
   - Register a new account
   - Start booking and shopping!

---

## 📖 User Guide

### Getting Started

1. **Register Account**
   - Click "Register" in navigation
   - Username: 3-50 characters (letters, numbers, underscores)
   - Password: Minimum 6 characters
   - Email: Optional

2. **Login**
   - Use your registered credentials
   - Session persists across pages

3. **Browse Book Store**
   - Click "Store" in navigation
   - View available books with prices
   - Check stock availability
   - Click "Buy Now" to purchase

4. **Track Orders**
   - Click "My Orders" to view purchases
   - See order ID, book title, price, date
   - All orders have "COMPLETED" status

5. **Manage Bookings**
   - Create service bookings
   - View all bookings with filters
   - Search by booking ID
   - Cancel bookings
   - View statistics

---

## 🏗️ Architecture

### Design Patterns

**1. Manager Pattern**
- `AuthManager`: User authentication operations
- `OrderManager`: Order and book management
- `BookingManager`: Booking business logic
- `DatabaseManager`: Data persistence layer
- `LoggerManager`: Centralized logging (Singleton)

**2. Model-View-Controller (MVC)**
- **Models**: `Booking`, database tables
- **Views**: Jinja2 HTML templates
- **Controllers**: Flask route handlers

**3. Decorator Pattern**
- `@login_required`: Route protection
- `@app.errorhandler`: Error handling

### Exception Hierarchy

```
BookingException (base)
├── InvalidInputError
├── BookingNotFoundError
├── BookingOperationError
├── AuthenticationError
├── UserNotFoundError
├── DuplicateUserError
├── BookNotFoundError
├── InsufficientStockError
└── OrderCreationError
```

---

## 🔒 Security Features

1. **Password Hashing**: SHA-256 (demo - use bcrypt in production)
2. **Input Validation**: Server-side validation on all forms
3. **Session Management**: Flask secure sessions
4. **SQL Injection Protection**: Parameterized queries
5. **Error Handling**: Graceful error messages (no stack traces to users)
6. **Login Protection**: Decorator prevents unauthorized access

---

## 📊 Pre-Loaded Sample Data

### Sample Books (8 items)

1. **Python Programming** - John Smith - $39.99
2. **Web Development Guide** - Sarah Johnson - $34.99
3. **Database Design** - Michael Chen - $44.99
4. **Machine Learning Basics** - Emily Davis - $49.99
5. **Data Structures** - Robert Brown - $37.99
6. **Software Engineering** - Lisa Anderson - $42.99
7. **Cloud Computing** - David Wilson - $45.99
8. **DevOps Handbook** - Jennifer Lee - $41.99

---

## 🧪 Testing Guide

### Test Scenarios

**Authentication**
```
✅ Register new user
✅ Login with valid credentials
✅ Login with invalid credentials (should fail)
✅ Access protected routes without login (redirects)
✅ Logout functionality
✅ Username validation (min 3 chars)
✅ Password validation (min 6 chars)
```

**Book Store**
```
✅ View all books
✅ Purchase book (stock decreases)
✅ Purchase out-of-stock book (should fail)
✅ View order history
✅ Order ID generation (ORD-XXXXXX format)
```

**Bookings**
```
✅ Create booking
✅ View all bookings
✅ Search booking by ID
✅ Cancel booking
✅ View statistics
```

---

## 🛠️ Technical Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.x |
| Web Framework | Flask 3.0.0 |
| Database | SQLite3 |
| Templating | Jinja2 |
| Frontend | HTML5, CSS3 |
| Authentication | Flask Sessions |
| Password Hashing | hashlib (SHA-256) |
| Logging | Python logging module |

---

## 📝 API Routes

### Public Routes
- `GET /` - Home dashboard
- `GET /register` - Registration form
- `POST /register` - Submit registration
- `GET /login` - Login form
- `POST /login` - Submit login

### Protected Routes (Login Required)
- `GET /store` - Book catalog
- `POST /buy/<book_id>` - Purchase book
- `GET /my-orders` - Order history
- `GET /logout` - Logout user
- `GET /create` - Create booking form
- `POST /create` - Submit booking
- `GET /bookings` - View all bookings
- `GET /search` - Search booking
- `POST /search` - Submit search
- `GET /cancel` - Cancel booking form
- `POST /cancel` - Submit cancellation
- `GET /statistics` - View statistics

---

## 🎨 UI Features

- **Responsive Design**: Mobile-friendly layout
- **Gradient Cards**: Modern card-based UI
- **Flash Messages**: User feedback (success, error, info)
- **Dynamic Navigation**: Changes based on login state
- **Professional Styling**: Consistent color scheme
- **Smooth Animations**: CSS transitions
- **Stock Indicators**: Visual availability status
- **Status Badges**: Order and booking status

---

## 📚 Code Quality

### Best Practices

✅ **Type Hints**: Python typing module throughout  
✅ **Docstrings**: Comprehensive documentation  
✅ **Error Handling**: Try-except blocks with logging  
✅ **Separation of Concerns**: Manager classes for different domains  
✅ **DRY Principle**: Reusable components  
✅ **Consistent Naming**: Clear variable/function names  
✅ **Input Validation**: Server-side validation  
✅ **Logging**: Operations and errors tracked  

---

## 🔄 Future Enhancements

**Phase 1**
- [ ] Password reset functionality
- [ ] Email verification
- [ ] Remember me checkbox
- [ ] User profile page

**Phase 2**
- [ ] Book reviews and ratings
- [ ] Shopping cart (multiple items)
- [ ] Payment gateway integration
- [ ] Admin dashboard

**Phase 3**
- [ ] RESTful API
- [ ] JWT authentication
- [ ] PostgreSQL migration
- [ ] Docker containerization

---

## 🐛 Troubleshooting

### Common Issues

**1. Import Errors**
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

**2. Port Already in Use**
```bash
# Solution: Change port in app.py or kill process
app.run(port=5001)  # Use different port
```

**3. Database Not Found**
```bash
# Solution: Database auto-creates on first run
# Just run: python app.py
```

**4. Login Required Errors**
```bash
# Solution: Make sure you're logged in
# Navigate to /login and authenticate
```

---

## 📄 License

This project is created for educational and internship assessment purposes.

---

## 👨‍💻 Author

**Senior Full-Stack Python Developer**  
Technical Assessment Project - 2024

---

## 🎓 Learning Outcomes

This project demonstrates:

1. **Full-Stack Development**: Frontend + Backend + Database
2. **Authentication Systems**: Session management, password hashing
3. **E-Commerce Fundamentals**: Products, orders, inventory
4. **OOP Design**: Managers, models, separation of concerns
5. **Database Design**: Multi-table relationships, foreign keys
6. **Web Security**: Input validation, SQL injection prevention
7. **Error Handling**: Custom exceptions, logging
8. **UI/UX**: Responsive design, user feedback
9. **Professional Practices**: Documentation, code organization

---

## 📞 Support

For questions or issues:
1. Check logs in `logs/` directory
2. Review exception messages in terminal
3. Verify database state: `sqlite3 bookings.db` then `.tables`, `SELECT * FROM users;`
4. Check browser console for frontend errors

---

**🎉 Happy Coding!**

*This application showcases a complete full-stack e-commerce system with authentication, demonstrating professional Python development skills suitable for technical assessments and internship portfolios.*
