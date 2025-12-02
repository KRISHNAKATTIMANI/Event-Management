-- ================================================
-- EventHub Database Schema
-- Online Event Management System
-- SQLite3 Database Schema with Sample Data
-- ================================================

-- Enable foreign key constraints
PRAGMA foreign_keys = ON;

-- ================================================
-- TABLE: users
-- Stores user profile information
-- ================================================

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    firebase_uid TEXT UNIQUE NOT NULL,           -- Firebase user ID
    name TEXT NOT NULL,                          -- User's full name
    email TEXT UNIQUE NOT NULL,                  -- User's email address
    phone TEXT,                                  -- User's phone number (optional)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_firebase_uid ON users(firebase_uid);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- ================================================
-- TABLE: events
-- Stores event information
-- ================================================

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,                         -- Event title
    description TEXT,                            -- Event description
    date TEXT NOT NULL,                         -- Event date (YYYY-MM-DD)
    time TEXT,                                  -- Event time (HH:MM)
    location TEXT,                              -- Event location/venue
    price REAL DEFAULT 0,                       -- Event price (0 = free)
    capacity INTEGER DEFAULT 100,               -- Maximum attendees
    image TEXT,                                 -- Event image path
    status TEXT DEFAULT 'active',               -- Event status (active/inactive)
    created_by TEXT,                            -- Created by (admin email)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for better performance
CREATE INDEX IF NOT EXISTS idx_events_date ON events(date);
CREATE INDEX IF NOT EXISTS idx_events_status ON events(status);

-- ================================================
-- TABLE: bookings
-- Stores event booking information
-- ================================================

CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,                    -- Reference to users table
    event_id INTEGER NOT NULL,                   -- Reference to events table
    status TEXT DEFAULT 'pending',               -- Booking status
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    payment_status TEXT DEFAULT 'pending',       -- Payment status
    notes TEXT,                                  -- Additional booking notes
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    FOREIGN KEY (event_id) REFERENCES events (id) ON DELETE CASCADE
);

-- Indexes for better performance
CREATE INDEX IF NOT EXISTS idx_bookings_user_id ON bookings(user_id);
CREATE INDEX IF NOT EXISTS idx_bookings_event_id ON bookings(event_id);
CREATE INDEX IF NOT EXISTS idx_bookings_status ON bookings(status);

-- Unique constraint to prevent duplicate bookings
CREATE UNIQUE INDEX IF NOT EXISTS idx_bookings_unique 
ON bookings(user_id, event_id);

-- ================================================
-- SAMPLE DATA INSERTION
-- ================================================

-- Sample Events Data
INSERT OR IGNORE INTO events (
    id, title, description, date, time, location, price, capacity, image
) VALUES 
(1, 'Tech Conference 2025', 
 'Annual technology conference featuring latest innovations and trends in software development, AI, and digital transformation.', 
 '2025-12-15', '09:00', 'Tech Center, Mumbai', 1500.00, 200, '/static/images/tech-conference.jpg'),

(2, 'Music Festival', 
 'Three-day music festival featuring local and international artists across multiple genres.', 
 '2025-12-20', '18:00', 'Central Park, Delhi', 2500.00, 500, '/static/images/music-festival.jpg'),

(3, 'Business Workshop', 
 'Interactive workshop on entrepreneurship, business strategy, and startup funding opportunities.', 
 '2025-12-10', '10:00', 'Business Hub, Bangalore', 800.00, 50, '/static/images/business-workshop.jpg'),

(4, 'Art Exhibition', 
 'Contemporary art exhibition featuring works from emerging and established artists.', 
 '2025-12-25', '11:00', 'Art Gallery, Pune', 300.00, 150, '/static/images/art-exhibition.jpg'),

(5, 'Sports Championship', 
 'Annual sports championship featuring multiple sports and competitions for all age groups.', 
 '2025-12-30', '08:00', 'Sports Complex, Hyderabad', 500.00, 300, '/static/images/sports-championship.jpg'),

(6, 'Food Festival', 
 'Culinary festival showcasing diverse cuisines, cooking demonstrations, and food competitions.', 
 '2025-12-28', '12:00', 'Food Court, Chennai', 400.00, 250, '/static/images/food-festival.jpg');

-- ================================================
-- DATABASE VIEWS
-- Useful views for common queries
-- ================================================

-- View: Event details with booking counts
CREATE VIEW IF NOT EXISTS v_events_with_bookings AS
SELECT 
    e.*,
    COUNT(b.id) as total_bookings,
    COUNT(CASE WHEN b.status = 'approved' THEN 1 END) as approved_bookings,
    COUNT(CASE WHEN b.status = 'pending' THEN 1 END) as pending_bookings,
    (e.capacity - COUNT(CASE WHEN b.status IN ('approved', 'pending') THEN 1 END)) as available_spots
FROM events e
LEFT JOIN bookings b ON e.id = b.event_id
WHERE e.status = 'active'
GROUP BY e.id;

-- View: User booking history with event details
CREATE VIEW IF NOT EXISTS v_user_bookings AS
SELECT 
    b.*,
    u.name as user_name,
    u.email as user_email,
    e.title as event_title,
    e.date as event_date,
    e.time as event_time,
    e.location as event_location,
    e.price as event_price
FROM bookings b
JOIN users u ON b.user_id = u.id
JOIN events e ON b.event_id = e.id;

-- View: Admin dashboard statistics
CREATE VIEW IF NOT EXISTS v_dashboard_stats AS
SELECT 
    (SELECT COUNT(*) FROM users) as total_users,
    (SELECT COUNT(*) FROM events WHERE status = 'active') as total_events,
    (SELECT COUNT(*) FROM bookings) as total_bookings,
    (SELECT COUNT(*) FROM bookings WHERE status = 'pending') as pending_bookings,
    (SELECT COUNT(*) FROM bookings WHERE status = 'approved') as approved_bookings,
    (SELECT COUNT(*) FROM bookings WHERE status = 'rejected') as rejected_bookings;

-- ================================================
-- STORED PROCEDURES (SQLite Functions)
-- ================================================

-- Function to get event availability
-- Note: SQLite doesn't support stored procedures, but we can use triggers

-- ================================================
-- TRIGGERS
-- ================================================

-- Trigger to update event updated_at timestamp
CREATE TRIGGER IF NOT EXISTS update_events_timestamp 
AFTER UPDATE ON events
FOR EACH ROW
BEGIN
    UPDATE events SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

-- Trigger to update user updated_at timestamp
CREATE TRIGGER IF NOT EXISTS update_users_timestamp 
AFTER UPDATE ON users
FOR EACH ROW
BEGIN
    UPDATE users SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

-- Trigger to prevent booking when event is at capacity
CREATE TRIGGER IF NOT EXISTS check_event_capacity
BEFORE INSERT ON bookings
FOR EACH ROW
WHEN (
    SELECT COUNT(*) FROM bookings 
    WHERE event_id = NEW.event_id 
    AND status IN ('approved', 'pending')
) >= (
    SELECT capacity FROM events WHERE id = NEW.event_id
)
BEGIN
    SELECT RAISE(ABORT, 'Event is at full capacity');
END;

-- ================================================
-- USEFUL QUERIES
-- ================================================

-- Query: Get upcoming events with availability
/*
SELECT 
    e.id,
    e.title,
    e.date,
    e.time,
    e.location,
    e.price,
    e.capacity,
    COUNT(b.id) as current_bookings,
    (e.capacity - COUNT(b.id)) as available_spots
FROM events e
LEFT JOIN bookings b ON e.id = b.event_id AND b.status IN ('approved', 'pending')
WHERE e.status = 'active' AND e.date >= date('now')
GROUP BY e.id
ORDER BY e.date ASC;
*/

-- Query: Get user's booking history
/*
SELECT 
    b.id,
    e.title,
    e.date,
    e.time,
    e.location,
    e.price,
    b.status,
    b.booking_date
FROM bookings b
JOIN events e ON b.event_id = e.id
WHERE b.user_id = ? -- User ID parameter
ORDER BY b.booking_date DESC;
*/

-- Query: Get popular events (most booked)
/*
SELECT 
    e.title,
    e.date,
    COUNT(b.id) as booking_count
FROM events e
LEFT JOIN bookings b ON e.id = b.event_id
WHERE e.status = 'active'
GROUP BY e.id
ORDER BY booking_count DESC
LIMIT 10;
*/

-- Query: Monthly booking statistics
/*
SELECT 
    strftime('%Y-%m', booking_date) as month,
    COUNT(*) as total_bookings,
    COUNT(CASE WHEN status = 'approved' THEN 1 END) as approved,
    COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending,
    COUNT(CASE WHEN status = 'rejected' THEN 1 END) as rejected
FROM bookings
WHERE booking_date >= date('now', '-12 months')
GROUP BY month
ORDER BY month;
*/

-- Query: Revenue by event
/*
SELECT 
    e.title,
    e.price,
    COUNT(b.id) as approved_bookings,
    (e.price * COUNT(b.id)) as total_revenue
FROM events e
JOIN bookings b ON e.id = b.event_id
WHERE b.status = 'approved' AND e.status = 'active'
GROUP BY e.id
ORDER BY total_revenue DESC;
*/

-- ================================================
-- DATABASE MAINTENANCE
-- ================================================

-- Clean up old data (run periodically)
-- DELETE FROM bookings WHERE status = 'rejected' AND booking_date < date('now', '-1 year');

-- Optimize database (run periodically)
-- VACUUM;
-- ANALYZE;

-- ================================================
-- BACKUP AND RESTORE
-- ================================================

-- Backup database
-- .backup backup_filename.db

-- Restore database  
-- .restore backup_filename.db

-- ================================================
-- SCHEMA VERSION
-- ================================================

CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT OR IGNORE INTO schema_version (version) VALUES (1);

-- ================================================
-- END OF SCHEMA
-- ================================================