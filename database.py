"""
Database module for Event Management System
SQLite3 database setup and operations
"""

import sqlite3
import os
from datetime import datetime

DATABASE_PATH = 'database.sqlite3'

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # This allows column access by name
    return conn

def init_db():
    """Initialize the database with required tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            firebase_uid TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create events table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            date TEXT NOT NULL,
            time TEXT,
            location TEXT,
            price REAL DEFAULT 0,
            capacity INTEGER DEFAULT 100,
            image TEXT,
            status TEXT DEFAULT 'active',
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create bookings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            status TEXT DEFAULT 'pending',
            booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            payment_status TEXT DEFAULT 'pending',
            notes TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (event_id) REFERENCES events (id)
        )
    ''')
    
    # Create indexes for better performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_firebase_uid ON users(firebase_uid)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_date ON events(date)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_bookings_user_id ON bookings(user_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_bookings_event_id ON bookings(event_id)')
    
    # Insert sample data if tables are empty
    cursor.execute('SELECT COUNT(*) FROM events')
    if cursor.fetchone()[0] == 0:
        insert_sample_data(cursor)
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

def insert_sample_data(cursor):
    """Insert sample events data"""
    sample_events = [
        {
            'title': 'Tech Conference 2025',
            'description': 'Annual technology conference featuring latest innovations and trends in software development, AI, and digital transformation.',
            'date': '2025-12-15',
            'time': '09:00',
            'location': 'Tech Center, Mumbai',
            'price': 1500.00,
            'capacity': 200,
            'image': '/static/images/tech-conference.jpg'
        },
        {
            'title': 'Music Festival',
            'description': 'Three-day music festival featuring local and international artists across multiple genres.',
            'date': '2025-12-20',
            'time': '18:00',
            'location': 'Central Park, Delhi',
            'price': 2500.00,
            'capacity': 500,
            'image': '/static/images/music-festival.jpg'
        },
        {
            'title': 'Business Workshop',
            'description': 'Interactive workshop on entrepreneurship, business strategy, and startup funding opportunities.',
            'date': '2025-12-10',
            'time': '10:00',
            'location': 'Business Hub, Bangalore',
            'price': 800.00,
            'capacity': 50,
            'image': '/static/images/business-workshop.jpg'
        },
        {
            'title': 'Art Exhibition',
            'description': 'Contemporary art exhibition featuring works from emerging and established artists.',
            'date': '2025-12-25',
            'time': '11:00',
            'location': 'Art Gallery, Pune',
            'price': 300.00,
            'capacity': 150,
            'image': '/static/images/art-exhibition.jpg'
        },
        {
            'title': 'Sports Championship',
            'description': 'Annual sports championship featuring multiple sports and competitions for all age groups.',
            'date': '2025-12-30',
            'time': '08:00',
            'location': 'Sports Complex, Hyderabad',
            'price': 500.00,
            'capacity': 300,
            'image': '/static/images/sports-championship.jpg'
        },
        {
            'title': 'Food Festival',
            'description': 'Culinary festival showcasing diverse cuisines, cooking demonstrations, and food competitions.',
            'date': '2025-12-28',
            'time': '12:00',
            'location': 'Food Court, Chennai',
            'price': 400.00,
            'capacity': 250,
            'image': '/static/images/food-festival.jpg'
        }
    ]
    
    for event in sample_events:
        cursor.execute('''
            INSERT INTO events (title, description, date, time, location, price, capacity, image)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            event['title'], event['description'], event['date'], event['time'],
            event['location'], event['price'], event['capacity'], event['image']
        ))

def get_user_by_firebase_uid(firebase_uid):
    """Get user by Firebase UID"""
    conn = get_db_connection()
    user = conn.execute(
        'SELECT * FROM users WHERE firebase_uid = ?',
        (firebase_uid,)
    ).fetchone()
    conn.close()
    return user

def create_user(firebase_uid, name, email, phone=None):
    """Create new user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO users (firebase_uid, name, email, phone)
        VALUES (?, ?, ?, ?)
    ''', (firebase_uid, name, email, phone))
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return user_id

def update_user(user_id, name, phone):
    """Update user information"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE users 
        SET name = ?, phone = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (name, phone, user_id))
    conn.commit()
    conn.close()

def update_user_with_photo(user_id, name, phone, photo_url):
    """Update user information including profile photo"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if photo_url column exists, if not add it
    try:
        cursor.execute('ALTER TABLE users ADD COLUMN photo_url TEXT')
    except:
        pass  # Column already exists
    
    cursor.execute('''
        UPDATE users 
        SET name = ?, phone = ?, photo_url = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (name, phone, photo_url, user_id))
    conn.commit()
    conn.close()

def get_all_events():
    """Get all active events"""
    conn = get_db_connection()
    events = conn.execute(
        'SELECT * FROM events WHERE status = "active" ORDER BY date ASC'
    ).fetchall()
    conn.close()
    return events

def get_event_by_id(event_id):
    """Get event by ID"""
    conn = get_db_connection()
    event = conn.execute(
        'SELECT * FROM events WHERE id = ?',
        (event_id,)
    ).fetchone()
    conn.close()
    return event

def create_event(title, description, date, time, location, price, capacity, image=None):
    """Create new event"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO events (title, description, date, time, location, price, capacity, image)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (title, description, date, time, location, price, capacity, image))
    event_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return event_id

def update_event(event_id, title, description, date, time, location, price, capacity, image=None, featured=0, status='active'):
    """Update event"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE events 
        SET title = ?, description = ?, date = ?, time = ?, location = ?, 
            price = ?, capacity = ?, image = ?, is_featured = ?, status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (title, description, date, time, location, price, capacity, image, featured, status, event_id))
    conn.commit()
    conn.close()

def delete_event(event_id):
    """Delete event permanently from database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # First delete all bookings associated with this event
    cursor.execute('DELETE FROM bookings WHERE event_id = ?', (event_id,))
    
    # Then delete the event itself
    cursor.execute('DELETE FROM events WHERE id = ?', (event_id,))
    
    conn.commit()
    conn.close()

def delete_user(user_id):
    """Delete user permanently from database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # First delete all bookings made by this user
    cursor.execute('DELETE FROM bookings WHERE user_id = ?', (user_id,))
    
    # Then delete the user itself
    cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
    
    conn.commit()
    conn.close()

def create_booking(user_id, event_id, notes=None):
    """Create new booking"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO bookings (user_id, event_id, notes)
        VALUES (?, ?, ?)
    ''', (user_id, event_id, notes))
    booking_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return booking_id

def get_user_bookings(user_id):
    """Get all bookings for a user"""
    conn = get_db_connection()
    bookings = conn.execute('''
        SELECT b.*, e.title, e.date, e.time, e.location, e.price
        FROM bookings b
        JOIN events e ON b.event_id = e.id
        WHERE b.user_id = ?
        ORDER BY e.date ASC, e.time ASC
    ''', (user_id,)).fetchall()
    conn.close()
    return bookings

def get_all_bookings():
    """Get all bookings for admin"""
    conn = get_db_connection()
    bookings = conn.execute('''
        SELECT b.*, u.name as user_name, u.email, e.title as event_title, e.date, e.time
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN events e ON b.event_id = e.id
        ORDER BY b.booking_date DESC
    ''').fetchall()
    conn.close()
    return bookings

def update_booking_status(booking_id, status):
    """Update booking status"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE bookings 
        SET status = ?
        WHERE id = ?
    ''', (status, booking_id))
    conn.commit()
    conn.close()

def create_user(firebase_uid, name, email, phone=None):
    """Create new user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO users (firebase_uid, name, email, phone)
            VALUES (?, ?, ?, ?)
        ''', (firebase_uid, name, email, phone))
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    except sqlite3.IntegrityError as e:
        conn.close()
        raise e

def get_dashboard_stats():
    """Get statistics for admin dashboard"""
    conn = get_db_connection()
    
    # Total users
    total_users = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    
    # Total events
    total_events = conn.execute('SELECT COUNT(*) FROM events WHERE status = "active"').fetchone()[0]
    
    # Total bookings
    total_bookings = conn.execute('SELECT COUNT(*) FROM bookings').fetchone()[0]
    
    # Pending bookings
    pending_bookings = conn.execute('SELECT COUNT(*) FROM bookings WHERE status = "pending"').fetchone()[0]
    
    conn.close()
    
    return {
        'total_users': total_users,
        'total_events': total_events,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings
    }

if __name__ == '__main__':
    init_db()