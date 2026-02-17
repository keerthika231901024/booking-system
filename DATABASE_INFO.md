# 🗄️ Database Implementation - SQLite Integration

## Overview

The Booking Management System now uses **SQLite database** for **permanent data storage**.

---

## 🔧 Database Details

### **Database File**
- **Name**: `bookings.db`
- **Location**: Project root directory
- **Type**: SQLite3 (built into Python, no installation needed)
- **Auto-created**: Database and tables are created automatically on first run

### **Table Schema**

```sql
CREATE TABLE bookings (
    booking_id TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    service_name TEXT NOT NULL,
    created_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'ACTIVE'
);
```

**Columns:**
- `booking_id` (TEXT, PRIMARY KEY) - Unique identifier (e.g., BK-A7F3K9)
- `customer_name` (TEXT, NOT NULL) - Customer's name
- `service_name` (TEXT, NOT NULL) - Service/Event name
- `created_at` (TEXT, NOT NULL) - Timestamp in 'YYYY-MM-DD HH:MM:SS' format
- `status` (TEXT, NOT NULL) - ACTIVE or CANCELLED

---

## 📦 New Module: database_manager.py

### **DatabaseManager Class**

Handles all SQLite operations with proper error handling:

**Methods:**
1. `insert_booking()` - Insert new booking into database
2. `get_booking()` - Retrieve booking by ID
3. `get_all_bookings()` - Retrieve all bookings with optional filter
4. `update_booking_status()` - Update booking status (for cancellation)
5. `delete_booking()` - Delete booking from database
6. `get_booking_count()` - Count bookings by status
7. `booking_id_exists()` - Check if booking ID exists

**Features:**
- ✅ Automatic table creation
- ✅ SQL injection prevention (parameterized queries)
- ✅ Error logging for all operations
- ✅ Connection management
- ✅ Row factory for named columns

---

## 🔄 Changes Made

### **Modified Files:**

**1. booking_manager.py**
- Changed from in-memory dictionary to database storage
- Added `_row_to_booking()` method to reconstruct objects from database
- All CRUD operations now interact with database
- Maintains OOP structure and exception handling

**2. booking_model.py**
- Updated `_generate_unique_id()` to check database for duplicates
- Ensures uniqueness across application restarts

**3. database_manager.py (NEW)**
- Complete database abstraction layer
- All SQL operations centralized
- Proper error handling and logging

---

## 🎯 Benefits of SQLite

### **Why SQLite?**

1. **No Installation Required** - Built into Python
2. **Single File Database** - Easy to backup and share
3. **Zero Configuration** - Works out of the box
4. **ACID Compliant** - Reliable transactions
5. **Perfect for Small-Medium Projects** - Up to 140 TB
6. **Portable** - Cross-platform compatibility

### **Data Persistence**

✅ **Before** (In-Memory):
- Data lost on server restart
- No permanent storage
- Only for demo purposes

✅ **After** (SQLite):
- Data persists across restarts
- Stored in `bookings.db` file
- Production-ready storage

---

## 💻 Usage Example

### **Create Booking (Saves to Database)**
```python
booking_manager = BookingManager()
booking = booking_manager.create_booking("John Doe", "Concert Ticket")
# Automatically saved to bookings.db
```

### **Retrieve from Database**
```python
booking = booking_manager.get_booking("BK-A7F3K9")
# Retrieved from bookings.db
```

### **View All (Generator from Database)**
```python
for booking in booking_manager.get_all_bookings():
    print(booking)
# Each booking loaded from database one at a time
```

---

## 🔒 Security Features

1. **Parameterized Queries** - Prevents SQL injection
   ```python
   cursor.execute('SELECT * FROM bookings WHERE booking_id = ?', (booking_id,))
   ```

2. **Input Validation** - All inputs validated before database operations

3. **Error Logging** - All database errors logged with timestamps

4. **Transaction Safety** - Automatic commit/rollback

---

## 📊 Database Operations

### **Insert Operation**
```python
db.insert_booking(
    booking_id="BK-A7F3K9",
    customer_name="John Doe",
    service_name="Concert Ticket",
    created_at="2026-02-17 14:30:00",
    status="ACTIVE"
)
```

### **Query Operation**
```python
# Get single booking
row = db.get_booking("BK-A7F3K9")

# Get all bookings
rows = db.get_all_bookings()

# Get filtered bookings
active_rows = db.get_all_bookings(status_filter="ACTIVE")
```

### **Update Operation**
```python
db.update_booking_status("BK-A7F3K9", "CANCELLED")
```

### **Count Operation**
```python
total = db.get_booking_count()
active = db.get_booking_count("ACTIVE")
```

---

## 🛠️ Viewing Database (Optional Tools)

### **Option 1: DB Browser for SQLite (GUI)**
- Download: https://sqlitebrowser.org/
- Open `bookings.db` file
- View/edit tables visually

### **Option 2: Command Line**
```bash
sqlite3 bookings.db
.tables
SELECT * FROM bookings;
.exit
```

### **Option 3: Python Script**
```python
import sqlite3
conn = sqlite3.connect('bookings.db')
cursor = conn.cursor()
cursor.execute('SELECT * FROM bookings')
for row in cursor.fetchall():
    print(row)
conn.close()
```

---

## 🎓 Interview Points - Database

### **"Why did you choose SQLite?"**
"SQLite is built into Python, requires zero configuration, and is perfect for this scale. It provides ACID-compliant transactions, supports millions of records, and stores everything in a single file. For a booking system prototype or small business, SQLite is ideal. In production with high traffic, I'd migrate to PostgreSQL."

### **"How do you prevent SQL injection?"**
"I use parameterized queries throughout the application. Instead of string concatenation, I pass parameters as tuples to cursor.execute(), which automatically sanitizes inputs. For example: `cursor.execute('SELECT * FROM bookings WHERE id = ?', (booking_id,))`"

### **"How does your database integrate with OOP?"**
"I created a DatabaseManager class that encapsulates all SQL operations. The BookingManager class uses DatabaseManager methods, maintaining separation of concerns. When retrieving data, I have a `_row_to_booking()` method that reconstructs Booking objects from database rows, preserving the object-oriented interface."

### **"What happens if the database is deleted?"**
"The application automatically recreates the database and tables on startup through the `_initialize_database()` method. However, all booking data would be lost. In production, I'd implement regular backups, database replication, and disaster recovery procedures."

---

## 🔄 Migration from In-Memory to Database

**No Data Migration Needed** - Fresh start with database

If you had existing data to migrate:
```python
# Example migration (if needed)
for booking_id, booking in old_bookings.items():
    db.insert_booking(
        booking.booking_id,
        booking.customer_name,
        booking.service_name,
        booking.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        booking.status
    )
```

---

## ✅ Verification

### **Check Database File**
After running the app, you should see:
- `bookings.db` file in project root
- Log entry: "Database initialized: bookings.db"

### **Test Persistence**
1. Create a booking
2. Stop the server
3. Restart the server
4. Booking still exists! ✅

---

**Database Integration Complete! 🎉**

Your bookings are now stored permanently in SQLite database.
