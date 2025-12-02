#!/usr/bin/env python3
"""
Update Food Festival event with image
"""

import sqlite3
import os

# Change to the correct directory
os.chdir(r'c:\Users\Pruthvi\OneDrive\Desktop\Event manage ment system')

try:
    conn = sqlite3.connect('database.sqlite3')
    cursor = conn.cursor()
    
    # Update the Food Festival event with image
    cursor.execute('''
        UPDATE events 
        SET image = '/static/images/events/food_festival_buffet.svg'
        WHERE title = 'Food Festival'
    ''')
    
    rows_updated = cursor.rowcount
    conn.commit()
    
    print(f"Successfully updated {rows_updated} event(s) with image")
    
    # Verify the update
    cursor.execute("SELECT title, image FROM events WHERE title = 'Food Festival'")
    result = cursor.fetchone()
    if result:
        print(f"Event: {result[0]}, Image: {result[1]}")
    else:
        print("Food Festival event not found")
        
except Exception as e:
    print(f"Error: {e}")
finally:
    if conn:
        conn.close()