"""
Update database schema to add new event management fields
"""
import sqlite3

DATABASE_PATH = 'database.sqlite3'

def update_events_table():
    """Add new columns to events table"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # List of new columns to add
    new_columns = [
        ("event_type", "TEXT DEFAULT 'other'"),
        ("is_new_launch", "INTEGER DEFAULT 0"),
        ("is_featured", "INTEGER DEFAULT 0"),
        ("organizer", "TEXT"),
        ("organizer_email", "TEXT"),
        ("special_instructions", "TEXT")
    ]
    
    for column_name, column_type in new_columns:
        try:
            cursor.execute(f"ALTER TABLE events ADD COLUMN {column_name} {column_type}")
            print(f"✅ Added column: {column_name}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print(f"ℹ️  Column '{column_name}' already exists")
            else:
                print(f"❌ Error adding column '{column_name}': {str(e)}")
    
    conn.commit()
    conn.close()
    print("\n✅ Database schema updated successfully!")

if __name__ == '__main__':
    print("Updating events table schema...\n")
    update_events_table()
