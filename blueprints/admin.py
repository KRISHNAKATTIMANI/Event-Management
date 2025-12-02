"""
Admin Blueprint
Admin dashboard with event management, user management, and booking approval
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from datetime import datetime
import os
from werkzeug.utils import secure_filename
from database import (
    get_all_events, get_event_by_id, create_event, update_event, delete_event,
    get_all_bookings, update_booking_status, get_dashboard_stats,
    get_db_connection, delete_user
)

admin_bp = Blueprint('admin', __name__)

# Configuration for file uploads
UPLOAD_FOLDER = 'static/images/events'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def admin_required(f):
    """Decorator to require admin authentication"""
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin') or 'user_token' not in session:
            flash('Admin access required', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Admin dashboard with statistics"""
    stats = get_dashboard_stats()
    
    # Get recent bookings
    conn = get_db_connection()
    recent_bookings = conn.execute('''
        SELECT b.*, u.name as user_name, u.email, e.title as event_title
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN events e ON b.event_id = e.id
        ORDER BY b.booking_date DESC
        LIMIT 5
    ''').fetchall()
    
    # Get upcoming events
    upcoming_events = conn.execute('''
        SELECT * FROM events 
        WHERE date >= ? AND status = 'active'
        ORDER BY date ASC
        LIMIT 5
    ''', (datetime.now().strftime('%Y-%m-%d'),)).fetchall()
    
    conn.close()
    
    return render_template('admin/dashboard.html', 
                         stats=stats, 
                         recent_bookings=recent_bookings,
                         upcoming_events=upcoming_events)

@admin_bp.route('/events')
@admin_required
def events():
    """List all events"""
    events = get_all_events()
    return render_template('admin/events.html', events=events)

@admin_bp.route('/events/add')
@admin_required
def add_event():
    """Display add event form"""
    return render_template('admin/add_event.html')

@admin_bp.route('/events/add', methods=['POST'])
@admin_required
def add_event_post():
    """Handle add event form submission"""
    try:
        title = request.form.get('title')
        description = request.form.get('description')
        date = request.form.get('date', '')  # Make optional with default empty string
        time = request.form.get('time', '')  # Make optional with default empty string
        location = request.form.get('location')
        price = float(request.form.get('price', 0))
        capacity = int(request.form.get('capacity', 100))
        event_type = request.form.get('event_type', 'other')
        status = request.form.get('status', 'active')
        is_new_launch = 1 if request.form.get('is_new_launch') else 0
        is_featured = 1 if request.form.get('is_featured') else 0
        organizer = request.form.get('organizer', '')
        organizer_email = request.form.get('organizer_email', '')
        special_instructions = request.form.get('special_instructions', '')
        
        if not all([title, description, location]):
            flash('Title, description, and location are required', 'error')
            return redirect(url_for('admin.add_event'))
        
        # Handle image selection (quick select or file upload)
        image_path = None
        
        # Check if custom file was uploaded first (takes priority)
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Add timestamp to avoid conflicts
                filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                
                # Create upload directory if it doesn't exist
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(file_path)
                image_path = f"/static/images/events/{filename}"
        
        # If no custom upload, check for quick image selection
        if not image_path:
            quick_image = request.form.get('quick_image')
            if quick_image:
                image_path = quick_image
        
        # Create event with additional fields
        from database import get_db_connection
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO events (title, description, date, time, location, price, capacity, image, 
                              event_type, status, is_new_launch, is_featured, organizer, 
                              organizer_email, special_instructions)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (title, description, date, time, location, price, capacity, image_path,
              event_type, status, is_new_launch, is_featured, organizer, 
              organizer_email, special_instructions))
        
        conn.commit()
        conn.close()
        
        if is_new_launch:
            flash('New event launched successfully! It will be highlighted for users.', 'success')
        else:
            flash('Event created successfully!', 'success')
        return redirect(url_for('admin.events'))
        
    except Exception as e:
        flash(f'Error creating event: {str(e)}', 'error')
        return redirect(url_for('admin.add_event'))

@admin_bp.route('/events/edit/<int:event_id>')
@admin_required
def edit_event(event_id):
    """Display edit event form"""
    event = get_event_by_id(event_id)
    if not event:
        flash('Event not found', 'error')
        return redirect(url_for('admin.events'))
    return render_template('admin/edit_event.html', event=event)

@admin_bp.route('/events/edit/<int:event_id>', methods=['POST'])
@admin_required
def edit_event_post(event_id):
    """Handle edit event form submission"""
    try:
        event = get_event_by_id(event_id)
        if not event:
            flash('Event not found', 'error')
            return redirect(url_for('admin.events'))
        
        title = request.form.get('title')
        description = request.form.get('description')
        date = request.form.get('date', '')  # Make optional
        time = request.form.get('time', '')  # Make optional
        location = request.form.get('location')
        price = float(request.form.get('price', 0))
        capacity = int(request.form.get('capacity', 100))
        featured = 1 if request.form.get('featured') == '1' else 0
        status = request.form.get('status', 'active')
        
        if not all([title, description, location]):
            flash('Title, description, and location are required', 'error')
            return redirect(url_for('admin.edit_event', event_id=event_id))
        
        # Handle file upload
        image_path = event['image']  # Keep existing image by default
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '' and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(file_path)
                image_path = f"/static/images/events/{filename}"
        
        # Update event
        update_event(event_id, title, description, date, time, location, price, capacity, image_path, featured, status)
        
        flash('Event updated successfully!', 'success')
        return redirect(url_for('admin.events'))
        
    except Exception as e:
        flash(f'Error updating event: {str(e)}', 'error')
        return redirect(url_for('admin.edit_event', event_id=event_id))

@admin_bp.route('/events/delete/<int:event_id>')
@admin_required
def delete_event_confirm(event_id):
    """Delete event (soft delete)"""
    try:
        event = get_event_by_id(event_id)
        if not event:
            flash('Event not found', 'error')
        else:
            delete_event(event_id)
            flash('Event deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting event: {str(e)}', 'error')
    
    return redirect(url_for('admin.events'))

@admin_bp.route('/bookings')
@admin_required
def bookings():
    """List all bookings"""
    bookings = get_all_bookings()
    return render_template('admin/bookings.html', bookings=bookings)

@admin_bp.route('/bookings/approve/<int:booking_id>')
@admin_required
def approve_booking(booking_id):
    """Approve a booking"""
    try:
        update_booking_status(booking_id, 'approved')
        flash('Booking approved successfully!', 'success')
    except Exception as e:
        flash(f'Error approving booking: {str(e)}', 'error')
    
    return redirect(url_for('admin.bookings'))

@admin_bp.route('/bookings/reject/<int:booking_id>')
@admin_required
def reject_booking(booking_id):
    """Reject a booking"""
    try:
        update_booking_status(booking_id, 'rejected')
        flash('Booking rejected successfully!', 'success')
    except Exception as e:
        flash(f'Error rejecting booking: {str(e)}', 'error')
    
    return redirect(url_for('admin.bookings'))

@admin_bp.route('/users')
@admin_required
def users():
    """List all users"""
    conn = get_db_connection()
    users = conn.execute('''
        SELECT u.*, COUNT(b.id) as total_bookings
        FROM users u
        LEFT JOIN bookings b ON u.id = b.user_id
        GROUP BY u.id
        ORDER BY u.created_at DESC
    ''').fetchall()
    conn.close()
    
    return render_template('admin/users.html', users=users)

@admin_bp.route('/users/delete/<int:user_id>')
@admin_required
def delete_user_confirm(user_id):
    """Delete a user permanently"""
    try:
        delete_user(user_id)
        flash('User deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting user: {str(e)}', 'error')
    
    return redirect(url_for('admin.users'))

@admin_bp.route('/profile')
@admin_required
def profile():
    """Admin profile page"""
    return render_template('admin/profile.html')

@admin_bp.route('/profile', methods=['POST'])
@admin_required
def profile_post():
    """Handle admin profile update"""
    try:
        # For admin users, we can only update basic info in session
        # since they're not stored in the users table
        name = request.form.get('name')
        
        if name:
            session['user_data']['name'] = name
            flash('Profile updated successfully!', 'success')
        else:
            flash('Name is required', 'error')
            
    except Exception as e:
        flash(f'Error updating profile: {str(e)}', 'error')
    
    return redirect(url_for('admin.profile'))

@admin_bp.route('/api/stats')
@admin_required
def api_stats():
    """API endpoint for dashboard statistics"""
    stats = get_dashboard_stats()
    
    # Get monthly booking data for charts
    conn = get_db_connection()
    monthly_data = conn.execute('''
        SELECT 
            strftime('%Y-%m', booking_date) as month,
            COUNT(*) as bookings
        FROM bookings
        WHERE booking_date >= date('now', '-12 months')
        GROUP BY month
        ORDER BY month
    ''').fetchall()
    
    # Get event popularity data
    event_data = conn.execute('''
        SELECT 
            e.title,
            COUNT(b.id) as bookings
        FROM events e
        LEFT JOIN bookings b ON e.id = b.event_id
        WHERE e.status = 'active'
        GROUP BY e.id, e.title
        ORDER BY bookings DESC
        LIMIT 5
    ''').fetchall()
    
    conn.close()
    
    return jsonify({
        'stats': stats,
        'monthly_bookings': [{'month': row['month'], 'bookings': row['bookings']} for row in monthly_data],
        'popular_events': [{'event': row['title'], 'bookings': row['bookings']} for row in event_data]
    })

@admin_bp.route('/reports')
@admin_required
def reports():
    """Reports and analytics page"""
    conn = get_db_connection()
    
    # Revenue by event
    revenue_data = conn.execute('''
        SELECT 
            e.title,
            e.price,
            COUNT(b.id) as bookings,
            (e.price * COUNT(b.id)) as revenue
        FROM events e
        LEFT JOIN bookings b ON e.id = b.event_id AND b.status = 'approved'
        WHERE e.status = 'active'
        GROUP BY e.id, e.title, e.price
        ORDER BY revenue DESC
    ''').fetchall()
    
    # Booking status distribution
    status_data = conn.execute('''
        SELECT 
            status,
            COUNT(*) as count
        FROM bookings
        GROUP BY status
    ''').fetchall()
    
    conn.close()
    
    return render_template('admin/reports.html', 
                         revenue_data=revenue_data,
                         status_data=status_data)