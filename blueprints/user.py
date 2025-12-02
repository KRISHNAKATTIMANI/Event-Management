"""
User Blueprint
User dashboard with event viewing, booking, and profile management
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from datetime import datetime
from database import (
    get_all_events, get_event_by_id, create_booking, get_user_bookings,
    update_user, update_user_with_photo, get_user_by_firebase_uid, get_db_connection
)

user_bp = Blueprint('user', __name__)

def user_required(f):
    """Decorator to require user authentication"""
    def decorated_function(*args, **kwargs):
        if 'user_token' not in session or session.get('is_admin'):
            flash('User access required', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

def auth_required(f):
    """Decorator to require authentication (user or admin)"""
    def decorated_function(*args, **kwargs):
        if 'user_token' not in session:
            flash('Please login to continue', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@user_bp.route('/dashboard')
@user_required
def dashboard():
    """User dashboard"""
    user_id = session['user_data']['id']
    
    # Get user's recent bookings
    recent_bookings = get_user_bookings(user_id)[:5]  # Last 5 bookings
    
    # Get upcoming events (exclude admin events)
    conn = get_db_connection()
    upcoming_events = conn.execute('''
        SELECT * FROM events 
        WHERE date >= ? AND status = 'active' 
        AND (organizer_email IS NULL OR organizer_email = '')
        ORDER BY date ASC
        LIMIT 6
    ''', (datetime.now().strftime('%Y-%m-%d'),)).fetchall()
    
    # Get user's booking statistics
    user_stats = conn.execute('''
        SELECT 
            COUNT(*) as total_bookings,
            COUNT(CASE WHEN status = 'approved' THEN 1 END) as approved_bookings,
            COUNT(CASE WHEN status = 'pending' THEN 1 END) as pending_bookings
        FROM bookings 
        WHERE user_id = ?
    ''', (user_id,)).fetchone()
    
    conn.close()
    
    return render_template('user/dashboard.html', 
                         recent_bookings=recent_bookings,
                         upcoming_events=upcoming_events,
                         user_stats=user_stats)

@user_bp.route('/explore')
@auth_required
def explore():
    """Main interaction page - Browse/Explore all events (including admin events)"""
    search = request.args.get('search', '')
    event_type = request.args.get('type', '')
    
    conn = get_db_connection()
    
    # Build query with filters (show ALL active events including admin-created)
    query = 'SELECT * FROM events WHERE status = "active"'
    params = []
    
    if search:
        query += ' AND (title LIKE ? OR description LIKE ? OR location LIKE ?)'
        search_param = f'%{search}%'
        params.extend([search_param, search_param, search_param])
    
    if event_type:
        query += ' AND event_type = ?'
        params.append(event_type)
    
    query += ' ORDER BY date ASC, is_featured DESC, is_new_launch DESC'
    
    events = conn.execute(query, params).fetchall()
    conn.close()
    
    return render_template('user/explore.html', events=events, search=search)

@user_bp.route('/events')
@user_required
def events():
    """List all available events"""
    # Get filter parameters
    search = request.args.get('search', '')
    date_filter = request.args.get('date', '')
    price_filter = request.args.get('price', '')
    
    conn = get_db_connection()
    
    # Build query with filters (exclude admin events)
    query = 'SELECT * FROM events WHERE status = "active" AND (organizer_email IS NULL OR organizer_email = "")'
    params = []
    
    if search:
        query += ' AND (title LIKE ? OR description LIKE ? OR location LIKE ?)'
        search_param = f'%{search}%'
        params.extend([search_param, search_param, search_param])
    
    if date_filter:
        if date_filter == 'today':
            query += ' AND date = ?'
            params.append(datetime.now().strftime('%Y-%m-%d'))
        elif date_filter == 'week':
            query += ' AND date BETWEEN ? AND ?'
            today = datetime.now()
            week_later = today.replace(day=today.day + 7)
            params.extend([today.strftime('%Y-%m-%d'), week_later.strftime('%Y-%m-%d')])
        elif date_filter == 'month':
            query += ' AND strftime("%Y-%m", date) = ?'
            params.append(datetime.now().strftime('%Y-%m'))
    
    if price_filter:
        if price_filter == 'free':
            query += ' AND price = 0'
        elif price_filter == 'under500':
            query += ' AND price > 0 AND price <= 500'
        elif price_filter == 'under1000':
            query += ' AND price > 500 AND price <= 1000'
        elif price_filter == 'over1000':
            query += ' AND price > 1000'
    
    query += ' ORDER BY date ASC'
    
    events = conn.execute(query, params).fetchall()
    conn.close()
    
    return render_template('user/events.html', 
                         events=events,
                         search=search,
                         date_filter=date_filter,
                         price_filter=price_filter)

@user_bp.route('/events/<int:event_id>')
@user_required
def event_detail(event_id):
    """Display event details"""
    event = get_event_by_id(event_id)
    if not event:
        flash('Event not found', 'error')
        return redirect(url_for('user.events'))
    
    # Check if user already booked this event
    user_id = session['user_data']['id']
    conn = get_db_connection()
    existing_booking = conn.execute('''
        SELECT * FROM bookings 
        WHERE user_id = ? AND event_id = ?
    ''', (user_id, event_id)).fetchone()
    
    # Get current bookings count
    booking_count = conn.execute('''
        SELECT COUNT(*) as count FROM bookings 
        WHERE event_id = ? AND status IN ('approved', 'pending')
    ''', (event_id,)).fetchone()
    
    conn.close()
    
    return render_template('user/event_detail.html', 
                         event=event,
                         existing_booking=existing_booking,
                         booking_count=booking_count['count'] if booking_count else 0)

@user_bp.route('/events/<int:event_id>/book', methods=['POST'])
@user_required
def book_event(event_id):
    """Handle event booking"""
    try:
        event = get_event_by_id(event_id)
        if not event:
            flash('Event not found', 'error')
            return redirect(url_for('user.events'))
        
        user_id = session['user_data']['id']
        
        # Check if user already booked this event
        conn = get_db_connection()
        existing_booking = conn.execute('''
            SELECT * FROM bookings 
            WHERE user_id = ? AND event_id = ?
        ''', (user_id, event_id)).fetchone()
        
        if existing_booking:
            flash('You have already booked this event', 'error')
            return redirect(url_for('user.event_detail', event_id=event_id))
        
        # Check event capacity
        booking_count = conn.execute('''
            SELECT COUNT(*) as count FROM bookings 
            WHERE event_id = ? AND status IN ('approved', 'pending')
        ''', (event_id,)).fetchone()
        
        if booking_count and booking_count['count'] >= event['capacity']:
            flash('Event is fully booked', 'error')
            return redirect(url_for('user.event_detail', event_id=event_id))
        
        conn.close()
        
        # Get optional notes
        notes = request.form.get('notes', '')
        
        # Create booking
        booking_id = create_booking(user_id, event_id, notes)
        
        flash('Event booked successfully! Your booking is pending approval.', 'success')
        return redirect(url_for('user.bookings'))
        
    except Exception as e:
        flash(f'Error booking event: {str(e)}', 'error')
        return redirect(url_for('user.event_detail', event_id=event_id))

@user_bp.route('/bookings')
@user_required
def bookings():
    """Display user's bookings"""
    user_id = session['user_data']['id']
    bookings = get_user_bookings(user_id)
    
    return render_template('user/bookings.html', bookings=bookings)

@user_bp.route('/bookings/<int:booking_id>/cancel')
@user_required
def cancel_booking(booking_id):
    """Cancel a booking"""
    try:
        user_id = session['user_data']['id']
        
        # Verify booking belongs to user
        conn = get_db_connection()
        booking = conn.execute('''
            SELECT * FROM bookings 
            WHERE id = ? AND user_id = ?
        ''', (booking_id, user_id)).fetchone()
        
        if not booking:
            flash('Booking not found', 'error')
            return redirect(url_for('user.bookings'))
        
        if booking['status'] in ['cancelled', 'rejected']:
            flash('Booking is already cancelled or rejected', 'error')
            return redirect(url_for('user.bookings'))
        
        # Update booking status
        conn.execute('''
            UPDATE bookings 
            SET status = 'cancelled' 
            WHERE id = ?
        ''', (booking_id,))
        conn.commit()
        conn.close()
        
        flash('Booking cancelled successfully', 'success')
        
    except Exception as e:
        flash(f'Error cancelling booking: {str(e)}', 'error')
    
    return redirect(url_for('user.bookings'))

@user_bp.route('/profile')
@user_required
def profile():
    """User profile page"""
    return render_template('user/profile.html')

@user_bp.route('/profile', methods=['POST'])
@user_required
def profile_post():
    """Handle profile update"""
    try:
        user_id = session['user_data']['id']
        name = request.form.get('name')
        phone = request.form.get('phone')
        
        if not name:
            flash('Name is required', 'error')
            return redirect(url_for('user.profile'))
        
        # Handle profile photo upload
        photo_url = session['user_data'].get('photo_url')
        if 'profile_photo' in request.files:
            file = request.files['profile_photo']
            if file and file.filename != '':
                # Validate file type
                allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
                if file.filename.lower().split('.')[-1] in allowed_extensions:
                    from werkzeug.utils import secure_filename
                    import os
                    from datetime import datetime
                    
                    # Create upload directory
                    upload_dir = 'static/images/profiles'
                    os.makedirs(upload_dir, exist_ok=True)
                    
                    # Generate unique filename
                    filename = f"profile_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file.filename.lower().split('.')[-1]}"
                    file_path = os.path.join(upload_dir, filename)
                    
                    # Save file
                    file.save(file_path)
                    photo_url = f"/static/images/profiles/{filename}"
                else:
                    flash('Please upload a valid image file (PNG, JPG, JPEG, or GIF)', 'error')
                    return redirect(url_for('user.profile'))
        
        # Update user in database (including photo)
        update_user_with_photo(user_id, name, phone, photo_url)
        
        # Update session data
        session['user_data']['name'] = name
        session['user_data']['phone'] = phone
        session['user_data']['photo_url'] = photo_url
        
        flash('Profile updated successfully!', 'success')
        
    except Exception as e:
        flash(f'Error updating profile: {str(e)}', 'error')
    
    return redirect(url_for('user.profile'))

@user_bp.route('/search')
@user_required
def search():
    """Search events"""
    query = request.args.get('q', '')
    
    if not query:
        return redirect(url_for('user.events'))
    
    conn = get_db_connection()
    events = conn.execute('''
        SELECT * FROM events 
        WHERE status = "active" 
        AND (title LIKE ? OR description LIKE ? OR location LIKE ?)
        ORDER BY date ASC
    ''', (f'%{query}%', f'%{query}%', f'%{query}%')).fetchall()
    conn.close()
    
    return render_template('user/search_results.html', 
                         events=events, 
                         query=query)

@user_bp.route('/api/events')
@user_required
def api_events():
    """API endpoint for events (for AJAX calls)"""
    events = get_all_events()
    
    # Convert to JSON-serializable format
    events_data = []
    for event in events:
        events_data.append({
            'id': event['id'],
            'title': event['title'],
            'description': event['description'],
            'date': event['date'],
            'time': event['time'],
            'location': event['location'],
            'price': event['price'],
            'capacity': event['capacity'],
            'image': event['image']
        })
    
    return jsonify(events_data)

@user_bp.route('/api/bookings')
@user_required
def api_bookings():
    """API endpoint for user's bookings"""
    user_id = session['user_data']['id']
    bookings = get_user_bookings(user_id)
    
    # Convert to JSON-serializable format
    bookings_data = []
    for booking in bookings:
        bookings_data.append({
            'id': booking['id'],
            'event_title': booking['title'],
            'event_date': booking['date'],
            'event_time': booking['time'],
            'location': booking['location'],
            'price': booking['price'],
            'status': booking['status'],
            'booking_date': booking['booking_date']
        })
    
    return jsonify(bookings_data)

@user_bp.route('/notifications')
@user_required
def notifications():
    """User notifications page"""
    user_id = session['user_data']['id']
    
    conn = get_db_connection()
    
    # Get booking status updates as notifications
    notifications = conn.execute('''
        SELECT 
            b.id,
            b.status,
            b.booking_date,
            e.title as event_title,
            e.date as event_date
        FROM bookings b
        JOIN events e ON b.event_id = e.id
        WHERE b.user_id = ?
        ORDER BY b.booking_date DESC
    ''', (user_id,)).fetchall()
    
    conn.close()
    
    return render_template('user/notifications.html', notifications=notifications)

@user_bp.route('/add-event')
@user_required
def add_user_event():
    """Display add event form for users"""
    return render_template('user/add_event.html')

@user_bp.route('/add-event', methods=['POST'])
@user_required
def add_user_event_post():
    """Handle user event creation"""
    try:
        from werkzeug.utils import secure_filename
        import os
        
        # Get form data
        title = request.form.get('title')
        description = request.form.get('description')
        date = request.form.get('date')
        time = request.form.get('time')
        location = request.form.get('location')
        price = float(request.form.get('price', 0))
        capacity = int(request.form.get('capacity'))
        event_type = request.form.get('event_type')
        
        # Handle image upload
        image_path = None
        quick_image = request.form.get('quick_image')
        
        if quick_image:
            image_path = quick_image
        elif 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                upload_folder = 'static/images/events'
                os.makedirs(upload_folder, exist_ok=True)
                file_path = os.path.join(upload_folder, filename)
                file.save(file_path)
                image_path = f'/static/images/events/{filename}'
        
        # Insert event into database (without organizer email so it's visible to all users)
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO events (title, description, date, time, location, price, capacity, image, 
                              event_type, status, is_new_launch, is_featured)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (title, description, date, time, location, price, capacity, image_path,
              event_type, 'active', 0, 0))
        
        conn.commit()
        conn.close()
        
        flash('Event created successfully!', 'success')
        return redirect(url_for('user.dashboard'))
        
    except Exception as e:
        flash(f'Error creating event: {str(e)}', 'error')
        return redirect(url_for('user.add_user_event'))
