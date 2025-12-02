# 🎉 EventHub - Online Event Management System

A modern, responsive event management system built with Flask, Firebase Authentication, and SQLite3. Features beautiful animations, role-based access control, and comprehensive event booking functionality.

## ✨ Features

### 🔐 Authentication & Security
- **Firebase Authentication** integration with REST API
- **Role-based access control** (Admin/User)
- **Secure session management** with Flask sessions
- **Password reset functionality** via Firebase
- **Input validation and sanitization**

### 👑 Admin Dashboard
- **Event Management**: Create, edit, delete events with image uploads
- **User Management**: View and manage registered users
- **Booking Management**: Approve/reject booking requests
- **Analytics Dashboard**: Real-time statistics and charts
- **Reports**: Revenue tracking and booking analytics

### 👤 User Dashboard
- **Event Discovery**: Browse and search events with filters
- **Event Booking**: Simple booking process with status tracking
- **Booking History**: View all past and current bookings
- **Profile Management**: Update personal information
- **Notifications**: Real-time booking status updates

### 🎨 Modern UI/UX
- **Responsive Design**: Works seamlessly on all devices
- **Beautiful Animations**: AOS.js, Animate.css, and GSAP integration
- **Interactive Charts**: Chart.js for data visualization
- **Modern CSS**: Gradients, shadows, and smooth transitions
- **Bootstrap 5**: Latest Bootstrap framework

### 🛠️ Technical Features
- **Modular Architecture**: Blueprint-based Flask structure
- **Database Management**: SQLite3 with efficient queries
- **File Upload**: Secure image upload for events
- **API Endpoints**: RESTful API design
- **Error Handling**: Comprehensive error management
- **Performance Optimized**: Fast loading and smooth interactions

## 📋 Prerequisites

Before you begin, ensure you have the following installed:
- **Python 3.8+**
- **pip** (Python package installer)
- **Git** (for cloning the repository)

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd "Event manage ment system"
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Firebase Configuration

1. **Create a Firebase Project**:
   - Go to [Firebase Console](https://console.firebase.google.com/)
   - Create a new project
   - Enable Authentication with Email/Password

2. **Get Firebase Credentials**:
   - Go to Project Settings → General
   - Copy your Firebase configuration

3. **Update Configuration File**:
   Edit `firebase_config.json`:
   ```json
   {
     "firebase_config": {
       "apiKey": "YOUR_API_KEY",
       "authDomain": "YOUR_PROJECT_ID.firebaseapp.com",
       "projectId": "YOUR_PROJECT_ID",
       "appId": "YOUR_APP_ID"
     },
     "admin_emails": [
       "admin@example.com",
       "manager@example.com"
     ],
     "firebase_web_api_key": "YOUR_FIREBASE_WEB_API_KEY"
   }
   ```

### 5. Initialize Database
```bash
python database.py
```

### 6. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 📱 Usage

### Demo Credentials

**For testing purposes, you can use these demo accounts:**

**Admin Account:**
- Email: admin@example.com
- Password: 123456

**User Account:**
- Email: user@example.com  
- Password: 123456

### Admin Workflow
1. **Login** with admin credentials
2. **Dashboard** shows system statistics
3. **Add Events** via Events → Add Event
4. **Manage Bookings** via Bookings section
5. **View Reports** for analytics

### User Workflow
1. **Register** or **Login** with user credentials
2. **Browse Events** in the Events section
3. **Book Events** by clicking "Book Now"
4. **Track Bookings** in My Bookings
5. **Update Profile** as needed

## 🗄️ Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    firebase_uid TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Events Table
```sql
CREATE TABLE events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    date TEXT NOT NULL,
    time TEXT,
    location TEXT,
    price REAL DEFAULT 0,
    capacity INTEGER DEFAULT 100,
    image TEXT,
    status TEXT DEFAULT 'active',
    created_by TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Bookings Table
```sql
CREATE TABLE bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    event_id INTEGER NOT NULL,
    status TEXT DEFAULT 'pending',
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    payment_status TEXT DEFAULT 'pending',
    notes TEXT,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (event_id) REFERENCES events (id)
);
```

## 🌐 API Endpoints

### Authentication Routes
- `POST /auth/login` - User login
- `POST /auth/register` - User registration
- `GET /auth/logout` - User logout
- `POST /auth/forgot-password` - Password reset

### Admin Routes
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/events` - List all events
- `POST /admin/events/add` - Create new event
- `POST /admin/events/edit/<id>` - Update event
- `GET /admin/events/delete/<id>` - Delete event
- `GET /admin/bookings` - List all bookings
- `GET /admin/users` - List all users

### User Routes
- `GET /user/dashboard` - User dashboard
- `GET /user/events` - List available events
- `GET /user/events/<id>` - Event details
- `POST /user/events/<id>/book` - Book event
- `GET /user/bookings` - User's bookings
- `GET /user/profile` - User profile

## 📂 Project Structure

```
Event Management System/
├── app.py                 # Main Flask application
├── database.py           # Database operations
├── firebase_config.json  # Firebase configuration
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── blueprints/          # Flask blueprints
│   ├── auth.py         # Authentication routes
│   ├── admin.py        # Admin routes
│   └── user.py         # User routes
├── static/             # Static files
│   ├── css/
│   │   └── main.css    # Main stylesheet
│   ├── js/
│   │   └── main.js     # Main JavaScript
│   └── images/         # Image uploads
└── templates/          # HTML templates
    ├── base.html       # Base template
    ├── index.html      # Landing page
    ├── home.html       # Public home page
    ├── auth/           # Authentication templates
    ├── admin/          # Admin templates
    └── user/           # User templates
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file for environment-specific configurations:
```env
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///database.sqlite3
```

### Flask Configuration
Update `app.py` for production:
```python
app.config['SECRET_KEY'] = 'your-production-secret-key'
app.config['DEBUG'] = False
```

## 🚀 Deployment

### Production Deployment

1. **Update Configuration**:
   - Set `DEBUG = False`
   - Use a strong secret key
   - Configure proper Firebase settings

2. **Web Server Setup**:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

3. **Nginx Configuration** (Optional):
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;
       
       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

### Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "app.py"]
```

Build and run:
```bash
docker build -t eventhub .
docker run -p 5000:5000 eventhub
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

If you encounter any issues:

1. Check the [Issues](https://github.com/your-repo/issues) page
2. Create a new issue with detailed information
3. Include error messages and steps to reproduce

## 🙏 Acknowledgments

- **Flask** - Web framework
- **Firebase** - Authentication service  
- **Bootstrap** - UI framework
- **AOS.js** - Animation library
- **GSAP** - Animation engine
- **Chart.js** - Charting library

---

**Built with ❤️ for amazing events!**