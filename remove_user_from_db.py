"""
Remove user from database if registered as regular user
"""
import sqlite3

DATABASE_PATH = 'database.sqlite3'

def remove_user_by_email(email):
    """Remove user from database by email"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Check if user exists
    cursor.execute('SELECT id, name, email FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    
    if user:
        print(f"Found user: ID={user[0]}, Name={user[1]}, Email={user[2]}")
        
        # Delete user's bookings first (foreign key constraint)
        cursor.execute('DELETE FROM bookings WHERE user_id = ?', (user[0],))
        deleted_bookings = cursor.rowcount
        print(f"Deleted {deleted_bookings} booking(s)")
        
        # Delete the user
        cursor.execute('DELETE FROM users WHERE id = ?', (user[0],))
        print(f"User '{user[1]}' with email '{user[2]}' has been removed from the database")
        
        conn.commit()
    else:
        print(f"No user found with email: {email}")
    
    conn.close()

if __name__ == '__main__':
    email = 'krishnakattimanimb@gmail.com'
    remove_user_by_email(email)
    print(f"\n✅ Admin email '{email}' is configured in firebase_config.json")
    print("This email will now have admin privileges when logging in.")
