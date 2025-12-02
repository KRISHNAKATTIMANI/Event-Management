import sqlite3
from datetime import datetime, timedelta

# Connect to database
conn = sqlite3.connect('database.sqlite3')
cursor = conn.cursor()

# Sample events data
events = [
    {
        'title': 'Annual Sports Meet 2025',
        'description': 'Join us for an exciting day of athletic competitions, team sports, and fun activities for all ages.',
        'date': (datetime.now() + timedelta(days=15)).strftime('%Y-%m-%d'),
        'time': '09:00 AM',
        'location': 'City Sports Complex, Bangalore',
        'capacity': 500,
        'price': 0,
        'event_type': 'sports',
        'status': 'active',
        'organizer_email': 'krishnakattimanimb@gmail.com',
        'is_featured': 1,
        'is_new_launch': 1,
        'image': '/static/images/events/sports.jpg'
    },
    {
        'title': 'Tech Conference 2025',
        'description': 'Leading technology conference featuring keynote speakers, workshops, and networking opportunities.',
        'date': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'),
        'time': '10:00 AM',
        'location': 'Convention Center, Mumbai',
        'capacity': 1000,
        'price': 2500,
        'event_type': 'conference',
        'status': 'active',
        'organizer_email': 'krishnakattimanimb@gmail.com',
        'is_featured': 1,
        'is_new_launch': 0,
        'image': '/static/images/events/conference.jpg'
    },
    {
        'title': 'Summer Music Festival',
        'description': 'Three-day music festival featuring top artists, food stalls, and entertainment zones.',
        'date': (datetime.now() + timedelta(days=45)).strftime('%Y-%m-%d'),
        'time': '06:00 PM',
        'location': 'Beach Park, Goa',
        'capacity': 2000,
        'price': 1500,
        'event_type': 'concert',
        'status': 'active',
        'organizer_email': 'krishnakattimanimb@gmail.com',
        'is_featured': 1,
        'is_new_launch': 1,
        'image': '/static/images/events/concert.jpg'
    },
    {
        'title': 'Professional Photography Workshop',
        'description': 'Learn advanced photography techniques from industry experts. Hands-on training included.',
        'date': (datetime.now() + timedelta(days=20)).strftime('%Y-%m-%d'),
        'time': '11:00 AM',
        'location': 'Art Studio, Delhi',
        'capacity': 50,
        'price': 3500,
        'event_type': 'workshop',
        'status': 'active',
        'organizer_email': 'krishnakattimanimb@gmail.com',
        'is_featured': 0,
        'is_new_launch': 1,
        'image': '/static/images/events/workshop.jpg'
    },
    {
        'title': 'Grand Wedding Celebration',
        'description': 'An elegant wedding ceremony with traditional rituals, dinner, and entertainment.',
        'date': (datetime.now() + timedelta(days=60)).strftime('%Y-%m-%d'),
        'time': '07:00 PM',
        'location': 'Royal Palace Hotel, Jaipur',
        'capacity': 800,
        'price': 0,
        'event_type': 'wedding',
        'status': 'active',
        'organizer_email': 'krishnakattimanimb@gmail.com',
        'is_featured': 1,
        'is_new_launch': 0,
        'image': '/static/images/events/wedding.jpg'
    },
    {
        'title': 'Kids Birthday Bash',
        'description': 'Fun-filled birthday party with games, magic show, face painting, and delicious treats.',
        'date': (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d'),
        'time': '04:00 PM',
        'location': 'Adventure Park, Chennai',
        'capacity': 100,
        'price': 500,
        'event_type': 'birthday',
        'status': 'active',
        'organizer_email': 'krishnakattimanimb@gmail.com',
        'is_featured': 0,
        'is_new_launch': 1,
        'image': '/static/images/events/birthday.jpg'
    },
    {
        'title': 'Business Networking Meet',
        'description': 'Connect with industry leaders, entrepreneurs, and professionals. Refreshments provided.',
        'date': (datetime.now() + timedelta(days=25)).strftime('%Y-%m-%d'),
        'time': '06:30 PM',
        'location': 'Business Hub, Pune',
        'capacity': 200,
        'price': 0,
        'event_type': 'conference',
        'status': 'active',
        'organizer_email': 'krishnakattimanimb@gmail.com',
        'is_featured': 0,
        'is_new_launch': 0,
        'image': '/static/images/events/conference.jpg'
    },
    {
        'title': 'Rock Band Concert',
        'description': 'Live rock concert featuring popular bands. High-energy performances guaranteed!',
        'date': (datetime.now() + timedelta(days=35)).strftime('%Y-%m-%d'),
        'time': '08:00 PM',
        'location': 'Stadium Arena, Hyderabad',
        'capacity': 1500,
        'price': 1200,
        'event_type': 'concert',
        'status': 'active',
        'organizer_email': 'krishnakattimanimb@gmail.com',
        'is_featured': 1,
        'is_new_launch': 0,
        'image': '/static/images/events/concert.jpg'
    }
]

# Insert events
for event in events:
    cursor.execute('''
        INSERT INTO events (title, description, date, time, location, capacity, price, 
                          event_type, status, organizer_email, is_featured, is_new_launch, image)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        event['title'], event['description'], event['date'], event['time'],
        event['location'], event['capacity'], event['price'], event['event_type'],
        event['status'], event['organizer_email'], event['is_featured'],
        event['is_new_launch'], event['image']
    ))

conn.commit()
print(f"✅ Successfully added {len(events)} sample events!")

# Show added events
cursor.execute('SELECT id, title, event_type, date FROM events ORDER BY id DESC LIMIT 10')
print("\n📋 Recently added events:")
for row in cursor.fetchall():
    print(f"  ID: {row[0]} | {row[1]} ({row[2]}) - {row[3]}")

conn.close()
