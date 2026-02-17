# 🏗️ System Architecture

## High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         WEB BROWSER                             │
│                     (User Interface)                            │
│                                                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │  Login   │  │  Store   │  │ Bookings │  │ Orders   │      │
│  │  Page    │  │  Page    │  │  Page    │  │  Page    │      │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP Requests
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FLASK WEB SERVER                          │
│                         (app.py)                                │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    ROUTE HANDLERS                       │   │
│  │                                                         │   │
│  │  /register   /login   /logout   /store   /buy         │   │
│  │  /bookings   /create  /cancel   /my-orders            │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              │                                  │
│                              │ Decorator Protection             │
│                              ▼                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              @login_required                            │   │
│  │        (Session-based Authentication)                   │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ Business Logic Calls
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                         │
│                     (Manager Classes)                           │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ AuthManager  │  │OrderManager  │  │BookingManager│         │
│  │              │  │              │  │              │         │
│  │ • register() │  │ • create()   │  │ • create()   │         │
│  │ • login()    │  │ • get_books()│  │ • get()      │         │
│  │ • validate() │  │ • get_orders│  │ • cancel()   │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                              │                                  │
│                              │ Data Operations                  │
│                              ▼                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              DatabaseManager                            │   │
│  │              (Singleton Pattern)                        │   │
│  │                                                         │   │
│  │  • create_user()    • get_user_by_username()          │   │
│  │  • create_order()   • get_user_orders()               │   │
│  │  • get_all_books()  • update_book_stock()             │   │
│  │  • create_booking() • get_booking_by_id()             │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ SQL Queries
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SQLITE DATABASE                            │
│                       (bookings.db)                             │
│                                                                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │  users   │  │  books   │  │ orders   │  │ bookings │      │
│  │          │  │          │  │          │  │          │      │
│  │ user_id  │  │ book_id  │  │ order_id │  │booking_id│      │
│  │ username │  │ title    │  │ user_id  │  │customer  │      │
│  │ password │  │ author   │  │ book_id  │  │service   │      │
│  │ email    │  │ price    │  │ price    │  │status    │      │
│  │ created  │  │ stock    │  │ date     │  │created   │      │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘      │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Interaction Flow

### 1. User Registration Flow

```
┌─────────┐     ┌──────────┐     ┌─────────────┐     ┌──────────┐     ┌──────────┐
│ Browser │────>│ /register│────>│AuthManager  │────>│ Database │────>│  users   │
│  (POST) │     │  Route   │     │.register()  │     │ Manager  │     │  table   │
└─────────┘     └──────────┘     └─────────────┘     └──────────┘     └──────────┘
                     │                  │
                     │                  ▼
                     │            Hash Password
                     │            (SHA-256)
                     │                  │
                     │                  ▼
                     │            Validate Input
                     │            (username, password)
                     │                  │
                     │                  ▼
                     │            INSERT INTO users
                     │                  │
                     ▼                  ▼
              Flash Message      Return user_id
              "Success!"
```

### 2. User Login Flow

```
┌─────────┐     ┌──────────┐     ┌─────────────┐     ┌──────────┐
│ Browser │────>│  /login  │────>│AuthManager  │────>│ Database │
│  (POST) │     │  Route   │     │.authenticate│     │ Manager  │
└─────────┘     └──────────┘     └─────────────┘     └──────────┘
                     │                  │                  │
                     │                  ▼                  ▼
                     │            Hash Password      SELECT FROM
                     │            Compare Hashes      users WHERE
                     │                  │             username=?
                     │                  ▼
                     │            Match Found?
                     │                  │
                     │              Yes │ No
                     │                  │  └──> AuthenticationError
                     │                  ▼
                     │            Store in Session
                     │            session['user_id']
                     │            session['username']
                     │                  │
                     ▼                  ▼
              Redirect to       Flash Message
              Dashboard         "Welcome!"
```

### 3. Book Purchase Flow

```
┌─────────┐     ┌──────────┐     ┌─────────────┐     ┌──────────┐
│ Browser │────>│ /buy/<id>│────>│OrderManager │────>│ Database │
│  (POST) │     │  Route   │     │.create_order│     │ Manager  │
└─────────┘     └──────────┘     └─────────────┘     └──────────┘
                     │                  │                  │
                     │                  ▼                  ▼
                     │            Check Stock        SELECT FROM
                     │            Available?          books WHERE
                     │                  │             book_id=?
                     │              Yes │ No
                     │                  │  └──> InsufficientStockError
                     │                  ▼
                     │            Generate Order ID
                     │            (ORD-XXXXXX)
                     │                  │
                     │                  ▼
                     │            INSERT INTO orders
                     │            UPDATE books SET
                     │            stock = stock - 1
                     │                  │
                     ▼                  ▼
              Redirect to       Flash Message
              My Orders         "Purchase Success!"
```

### 4. View Orders Flow

```
┌─────────┐     ┌──────────┐     ┌─────────────┐     ┌──────────┐
│ Browser │────>│/my-orders│────>│OrderManager │────>│ Database │
│  (GET)  │     │  Route   │     │.get_user_   │     │ Manager  │
│         │     │          │     │  orders()   │     │          │
└─────────┘     └──────────┘     └─────────────┘     └──────────┘
                     │                  │                  │
                     │                  ▼                  ▼
                     │            Get user_id        SELECT FROM
                     │            from session       orders WHERE
                     │                  │             user_id=?
                     │                  ▼
                     │            Convert rows
                     │            to dictionaries
                     │                  │
                     ▼                  ▼
              Render Template   Pass orders list
              my_orders.html    to template
```

---

## Data Flow Diagram

### Request Processing Pipeline

```
HTTP Request
     │
     ▼
┌─────────────────┐
│  Flask Router   │ ◄── Route matching (@app.route)
└─────────────────┘
     │
     ▼
┌─────────────────┐
│  Decorator      │ ◄── @login_required check
│  Middleware     │     (session validation)
└─────────────────┘
     │
     ▼
┌─────────────────┐
│  Route Handler  │ ◄── Process request
│  Function       │     Extract parameters
└─────────────────┘
     │
     ▼
┌─────────────────┐
│  Manager Class  │ ◄── Business logic
│  Method Call    │     Validation
└─────────────────┘
     │
     ▼
┌─────────────────┐
│  Database       │ ◄── SQL execution
│  Manager        │     Transaction handling
└─────────────────┘
     │
     ▼
┌─────────────────┐
│  SQLite DB      │ ◄── Data persistence
│  Operations     │     CRUD operations
└─────────────────┘
     │
     ▼
Response (HTML/JSON/Redirect)
```

---

## Exception Handling Flow

```
┌─────────────────┐
│   Operation     │
│   Executed      │
└─────────────────┘
     │
     ▼
   Error?
     │
  Yes│ No
     │  └──> Success Response
     ▼
┌─────────────────┐
│ Custom          │
│ Exception       │
│ Raised          │
└─────────────────┘
     │
     ▼
┌─────────────────┐
│ Logger Manager  │ ◄── Log error details
│ .log_error()    │     Timestamp, context
└─────────────────┘
     │
     ▼
┌─────────────────┐
│ Exception       │ ◄── Convert to dict
│ .to_dict()      │     User-friendly message
└─────────────────┘
     │
     ▼
┌─────────────────┐
│ Flash Message   │ ◄── Display to user
│ (Error Alert)   │     Red notification
└─────────────────┘
     │
     ▼
┌─────────────────┐
│ Redirect to     │ ◄── Return to form
│ Error Page      │     or previous page
└─────────────────┘
```

---

## Session Management

```
┌─────────────────────────────────────────┐
│         Flask Session Cookie            │
│                                         │
│  session = {                            │
│    'user_id': 1,                        │
│    'username': 'demo_user',             │
│    '_permanent': False                  │
│  }                                      │
│                                         │
│  Stored in: Browser Cookie              │
│  Signed with: SECRET_KEY                │
│  Expires: On browser close              │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│      @login_required Decorator          │
│                                         │
│  if 'user_id' not in session:           │
│      redirect to login                  │
│  else:                                  │
│      allow access                       │
└─────────────────────────────────────────┘
```

---

## Database Relationships

```
┌──────────────┐
│    users     │
│              │
│  PK: user_id │───────┐
│   username   │       │
│   password   │       │
│   email      │       │
└──────────────┘       │
                       │
                       │ 1:N
                       │
                       ▼
              ┌──────────────┐
              │   orders     │
              │              │
              │PK: order_id  │
              │FK: user_id   │───┐
              │FK: book_id   │   │
              │   price      │   │
              │   date       │   │
              └──────────────┘   │
                                 │
                                 │ N:1
                                 │
                                 ▼
                        ┌──────────────┐
                        │    books     │
                        │              │
                        │ PK: book_id  │
                        │   title      │
                        │   author     │
                        │   price      │
                        │   stock      │
                        └──────────────┘

┌──────────────┐
│  bookings    │  (Independent table)
│              │
│PK: booking_id│
│ customer     │
│ service      │
│ status       │
└──────────────┘
```

---

## Logging Architecture

```
┌─────────────────────────────────────────┐
│         LoggerManager                   │
│         (Singleton Pattern)             │
│                                         │
│  ┌──────────────────────────────────┐   │
│  │  Single Logger Instance          │   │
│  │                                  │   │
│  │  • log_operation()               │   │
│  │  • log_error()                   │   │
│  │  • info(), warning(), error()    │   │
│  └──────────────────────────────────┘   │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│         File Handler                    │
│                                         │
│  Path: logs/booking_system_*.log        │
│  Format: [TIMESTAMP] [LEVEL] Message    │
│  Rotation: Daily                        │
└─────────────────────────────────────────┘
```

---

## Security Layers

```
┌─────────────────────────────────────────┐
│  1. Input Validation                    │
│     • Min/max length checks             │
│     • Pattern matching (regex)          │
│     • Type checking                     │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  2. Authentication                      │
│     • Password hashing (SHA-256)        │
│     • Session validation                │
│     • Login required decorator          │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  3. Database Security                   │
│     • Parameterized queries             │
│     • SQL injection prevention          │
│     • Foreign key constraints           │
└─────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────┐
│  4. Error Handling                      │
│     • No stack traces to users          │
│     • Custom exception messages         │
│     • Graceful error pages              │
└─────────────────────────────────────────┘
```

---

## Scalability Considerations

### Current Architecture (Demo/MVP)
- Single SQLite database file
- Flask development server
- File-based logging
- In-memory sessions

### Production Migration Path
```
SQLite ──────────> PostgreSQL/MySQL
                   (Multi-user, concurrent access)

Flask Dev Server ─> Gunicorn/uWSGI + Nginx
                   (Production WSGI server + reverse proxy)

File Logging ─────> Centralized Logging (ELK Stack)
                   (Elasticsearch, Logstash, Kibana)

Flask Sessions ───> Redis Sessions
                   (Distributed session storage)

SHA-256 ──────────> bcrypt/Argon2
                   (Stronger password hashing)
```

---

This architecture demonstrates a clear separation of concerns, modular design, and professional development practices suitable for real-world applications.
