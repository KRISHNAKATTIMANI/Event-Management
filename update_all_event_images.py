#!/usr/bin/env python3
"""
Update all events with real images and create sample events
"""

import sqlite3
import os

# Change to the correct directory
os.chdir(r'c:\Users\Pruthvi\OneDrive\Desktop\Event manage ment system')

try:
    conn = sqlite3.connect('database.sqlite3')
    cursor = conn.cursor()
    
    # Update existing events with real images
    updates = [
        ("Wedding Hall", "/static/images/events/wedding.jpg"),
        ("Food Festival", "/static/images/events/food.jpg"),
    ]
    
    for event_title, image_path in updates:
        cursor.execute('''
            UPDATE events 
            SET image = ?
            WHERE title = ?
        ''', (image_path, event_title))
        print(f"Updated {event_title} with image {image_path}")
    
    # Create additional sample events if they don't exist
    sample_events = [
        ("Birthday Celebration", "Magical birthday party with decorations, balloons, and cake", "2025-12-15", "15:00", "Party Hall, Mumbai", 800.0, 50, "/static/images/events/birthday.jpg"),
        ("Function Hall Event", "Elegant function hall with beautiful decorations for any occasion", "2025-12-20", "18:00", "Grand Function Hall, Delhi", 1200.0, 100, "/static/images/events/function_hall.jpg"),
    ]
    
    for event_data in sample_events:
        # Check if event already exists
        cursor.execute("SELECT id FROM events WHERE title = ?", (event_data[0],))
        if not cursor.fetchone():
            cursor.execute('''
                INSERT INTO events (title, description, date, time, location, price, capacity, image)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', event_data)
            print(f"Created new event: {event_data[0]}")
        else:
            # Update existing event with image
            cursor.execute('''
                UPDATE events 
                SET image = ?
                WHERE title = ?
            ''', (event_data[7], event_data[0]))
            print(f"Updated existing event: {event_data[0]}")
    
    conn.commit()
    
    # Verify all events
    cursor.execute("SELECT title, image FROM events")
    events = cursor.fetchall()
    
    print("\nAll events with images:")
    for event in events:
        print(f"- {event[0]}: {event[1]}")
        
except Exception as e:
    print(f"Error: {e}")
finally:
    if conn:
        conn.close()