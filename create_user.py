"""
Script to create a new user in the Event Management System database
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import create_user, get_db_connection
import sqlite3

def add_user():
    """Add the specified user to the database"""
    try:
        # User details
        email = "krishnakattimanimb@gmail.com"
        name = "Krishna Kattimani"
        firebase_uid = f"local_user_{email}"  # Since we don't have Firebase setup yet
        phone = None
        
        # Create the user
        user_id = create_user(firebase_uid, name, email, phone)
        print(f"✅ User created successfully!")
        print(f"   ID: {user_id}")
        print(f"   Name: {name}")
        print(f"   Email: {email}")
        print(f"   Firebase UID: {firebase_uid}")
        
        # Verify the user was created
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        
        if user:
            print(f"\n✅ User verification successful:")
            print(f"   Database ID: {user['id']}")
            print(f"   Created at: {user['created_at']}")
        
        print(f"\n📝 Note: Password 'raju123' will be handled by Firebase Authentication when configured.")
        
    except sqlite3.IntegrityError:
        print(f"❌ User with email {email} already exists!")
    except Exception as e:
        print(f"❌ Error creating user: {str(e)}")

if __name__ == '__main__':
    add_user()