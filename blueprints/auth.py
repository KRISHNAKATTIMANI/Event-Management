"""
Authentication Blueprint
Handles Firebase authentication, login, logout, and user registration
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
import requests
import json
import os
from database import get_user_by_firebase_uid, create_user

auth_bp = Blueprint('auth', __name__)

# Load Firebase configuration
with open('firebase_config.json', 'r') as f:
    config = json.load(f)

FIREBASE_WEB_API_KEY = config['firebase_web_api_key']
ADMIN_EMAILS = config['admin_emails']

@auth_bp.route('/login')
def login():
    """Display login page with featured events carousel"""
    from database import get_db_connection
    
    # Get featured events with images for carousel
    conn = get_db_connection()
    featured_events = conn.execute('''
        SELECT title, description, image, location, price 
        FROM events 
        WHERE status = 'active' AND image IS NOT NULL 
        ORDER BY created_at DESC 
        LIMIT 4
    ''').fetchall()
    conn.close()
    
    return render_template('auth/login.html', featured_events=featured_events)

@auth_bp.route('/register')
def register():
    """Display registration page"""
    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['POST'])
def login_post():
    """Handle login form submission"""
    try:
        email = request.form.get('email')
        password = request.form.get('password')
        account_type = request.form.get('accountType', 'user')  # Default to user if not specified
        
        if not email or not password:
            flash('Email and password are required', 'error')
            return redirect(url_for('auth.login'))
        
        # Authenticate with Firebase
        auth_data = authenticate_with_firebase(email, password)
        
        if auth_data:
            # Check if user is admin based on account type selection or predefined admin emails
            is_admin = (account_type == 'admin') or (email in ADMIN_EMAILS)
            
            # Store session data
            session['user_token'] = auth_data['idToken']
            session['firebase_uid'] = auth_data['localId']
            session['user_email'] = email
            session['is_admin'] = is_admin
            
            if is_admin:
                # Admin user - store basic info in session
                session['user_data'] = {
                    'name': email.split('@')[0].title(),
                    'email': email,
                    'role': 'admin'
                }
                flash('Welcome Admin!', 'success')
                return redirect(url_for('admin.dashboard'))
            else:
                # Regular user - check if exists in database
                user = get_user_by_firebase_uid(auth_data['localId'])
                if user:
                    session['user_data'] = {
                        'id': user['id'],
                        'name': user['name'],
                        'email': user['email'],
                        'phone': user['phone'],
                        'photo_url': user['photo_url'] if 'photo_url' in user.keys() else None,
                        'role': 'user'
                    }
                    flash(f'Welcome back, {user["name"]}!', 'success')
                    return redirect(url_for('user.explore'))
                else:
                    # New user - redirect to profile completion
                    flash('Please complete your profile', 'info')
                    return redirect(url_for('auth.complete_profile'))
        else:
            flash('Invalid credentials', 'error')
            return redirect(url_for('auth.login'))
            
    except Exception as e:
        flash(f'Login error: {str(e)}', 'error')
        return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['POST'])
def register_post():
    """Handle registration form submission"""
    try:
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        full_name = request.form.get('full_name')
        account_type = request.form.get('account_type')
        phone = request.form.get('phone', '')
        
        if not all([email, password, confirm_password, full_name, account_type]):
            flash('All fields are required', 'error')
            return redirect(url_for('auth.register'))
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return redirect(url_for('auth.register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters', 'error')
            return redirect(url_for('auth.register'))
        
        # Register with Firebase
        auth_data = register_with_firebase(email, password)
        
        if auth_data:
            # Store session data
            session['user_token'] = auth_data['idToken']
            session['firebase_uid'] = auth_data['localId']
            session['user_email'] = email
            
            # Determine admin status based on account type and email
            is_admin = (account_type == 'admin') or (email in ADMIN_EMAILS)
            session['is_admin'] = is_admin
            
            if is_admin:
                # Admin registration
                session['user_data'] = {
                    'name': full_name,
                    'email': email,
                    'phone': phone,
                    'role': 'admin'
                }
                flash('Admin account created successfully!', 'success')
                return redirect(url_for('admin.dashboard'))
            else:
                # Regular user registration - create user record directly with phone
                try:
                    user_id = create_user(
                        firebase_uid=auth_data['localId'],
                        name=full_name,
                        email=email,
                        phone=phone
                    )
                    session['user_data'] = {
                        'id': user_id,
                        'name': full_name,
                        'email': email,
                        'phone': phone,
                        'photo_url': None,
                        'role': 'user'
                    }
                    flash(f'Welcome {full_name}! Your account has been created successfully.', 'success')
                    return redirect(url_for('user.explore'))
                except Exception as e:
                    flash(f'Error creating user profile: {str(e)}', 'error')
                    return redirect(url_for('auth.register'))
        else:
            flash('Registration failed. Email may already exist.', 'error')
            return redirect(url_for('auth.register'))
            
    except Exception as e:
        flash(f'Registration error: {str(e)}', 'error')
        return redirect(url_for('auth.register'))

@auth_bp.route('/complete-profile')
def complete_profile():
    """Display profile completion page for new users"""
    if 'firebase_uid' not in session or session.get('is_admin'):
        return redirect(url_for('index'))
    return render_template('auth/complete_profile.html')

@auth_bp.route('/complete-profile', methods=['POST'])
def complete_profile_post():
    """Handle profile completion"""
    try:
        if 'firebase_uid' not in session:
            flash('Session expired. Please login again.', 'error')
            return redirect(url_for('auth.login'))
        
        name = request.form.get('name')
        phone = request.form.get('phone')
        
        if not name:
            flash('Name is required', 'error')
            return redirect(url_for('auth.complete_profile'))
        
        # Create user in database
        user_id = create_user(
            firebase_uid=session['firebase_uid'],
            name=name,
            email=session['user_email'],
            phone=phone
        )
        
        # Update session data
        session['user_data'] = {
            'id': user_id,
            'name': name,
            'email': session['user_email'],
            'phone': phone,
            'photo_url': None,
            'role': 'user'
        }
        
        flash('Profile created successfully!', 'success')
        return redirect(url_for('user.explore'))
        
    except Exception as e:
        flash(f'Error creating profile: {str(e)}', 'error')
        return redirect(url_for('auth.complete_profile'))

@auth_bp.route('/logout')
def logout():
    """Handle user logout"""
    # Clear session
    session.clear()
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('index'))

@auth_bp.route('/forgot-password')
def forgot_password():
    """Display forgot password page"""
    return render_template('auth/forgot_password.html')

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password_post():
    """Handle forgot password request"""
    try:
        email = request.form.get('email')
        
        if not email:
            flash('Email is required', 'error')
            return redirect(url_for('auth.forgot_password'))
        
        # Send password reset email via Firebase
        success = send_password_reset_email(email)
        
        if success:
            flash('Password reset email sent. Check your inbox.', 'success')
        else:
            flash('Error sending password reset email', 'error')
            
        return redirect(url_for('auth.login'))
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('auth.forgot_password'))

def authenticate_with_firebase(email, password):
    """Authenticate user with Firebase Auth REST API"""
    try:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_WEB_API_KEY}"
        
        payload = {
            "email": email,
            "password": password,
            "returnSecureToken": True
        }
        
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
            
    except Exception as e:
        print(f"Firebase auth error: {e}")
        return None

def register_with_firebase(email, password):
    """Register user with Firebase Auth REST API"""
    try:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FIREBASE_WEB_API_KEY}"
        
        payload = {
            "email": email,
            "password": password,
            "returnSecureToken": True
        }
        
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
            
    except Exception as e:
        print(f"Firebase registration error: {e}")
        return None

def send_password_reset_email(email):
    """Send password reset email via Firebase"""
    try:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode?key={FIREBASE_WEB_API_KEY}"
        
        payload = {
            "requestType": "PASSWORD_RESET",
            "email": email
        }
        
        response = requests.post(url, json=payload)
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"Password reset error: {e}")
        return False

def verify_firebase_token(token):
    """Verify Firebase ID token"""
    try:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:lookup?key={FIREBASE_WEB_API_KEY}"
        
        payload = {
            "idToken": token
        }
        
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
            
    except Exception as e:
        print(f"Token verification error: {e}")
        return None