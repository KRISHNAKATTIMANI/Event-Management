"""
Online Event Management System
Main Flask Application with Firebase Authentication
"""

from flask import Flask, render_template, session, redirect, url_for, request, flash, jsonify
from datetime import datetime, timedelta
import sqlite3
import json
import os
from blueprints.auth import auth_bp
from blueprints.admin import admin_bp
from blueprints.user import user_bp
from database import init_db

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-change-this'  # Change in production
app.config['DATABASE'] = 'database.sqlite3'

# Register Blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(user_bp, url_prefix='/user')

@app.before_request
def initialize_database():
    """Initialize the database on first request"""
    if not hasattr(app, 'db_initialized'):
        init_db()
        app.db_initialized = True

@app.route('/')
def index():
    """Home page - redirect based on authentication status"""
    if 'user_token' in session:
        if session.get('is_admin'):
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('user.dashboard'))
    return render_template('index.html')

@app.route('/home')
def home():
    """Public home page with events preview"""
    db = sqlite3.connect(app.config['DATABASE'])
    db.row_factory = sqlite3.Row  # This enables column access by name
    cursor = db.cursor()
    
    # Get upcoming events for preview
    cursor.execute('''
        SELECT id, title, date, price, description, image, location 
        FROM events 
        WHERE date >= ? AND status = 'active'
        ORDER BY date ASC 
        LIMIT 6
    ''', (datetime.now().strftime('%Y-%m-%d'),))
    
    events = cursor.fetchall()
    db.close()
    
    return render_template('home.html', events=events)

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', error_code=404, error_message="Page not found"), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('error.html', error_code=500, error_message="Internal server error"), 500

@app.context_processor
def inject_user():
    """Make user data available in all templates"""
    return dict(
        current_user=session.get('user_data'),
        is_admin=session.get('is_admin', False),
        is_authenticated='user_token' in session
    )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)