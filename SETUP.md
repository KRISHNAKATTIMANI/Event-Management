# ⚡ EventHub Setup Guide

Complete step-by-step setup instructions for the EventHub Event Management System.

## 📋 Prerequisites

Before starting, ensure you have the following installed:

### Required Software
- **Python 3.8 or higher** ([Download](https://www.python.org/downloads/))
- **Git** ([Download](https://git-scm.com/downloads))
- **Text Editor/IDE** (VS Code, PyCharm, etc.)
- **Web Browser** (Chrome, Firefox, Safari, Edge)

### Firebase Account
- **Google Account** for Firebase Console access
- **Firebase Project** (we'll create this in the setup)

## 🚀 Installation Steps

### Step 1: Clone/Download the Project

**Option A: If you have Git installed**
```bash
git clone <repository-url>
cd "Event manage ment system"
```

**Option B: Download ZIP file**
1. Download the project ZIP file
2. Extract to your desired location
3. Open terminal/command prompt in the project folder

### Step 2: Create Virtual Environment

It's recommended to use a virtual environment to avoid conflicts with other Python projects.

**Windows:**
```cmd
python -m venv eventhub_env
eventhub_env\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv eventhub_env
source eventhub_env/bin/activate
```

**Verify virtual environment is active:**
Your command prompt should show `(eventhub_env)` at the beginning.

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

**If you encounter errors, try:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Firebase Setup

This is the most important step for authentication to work properly.

#### 4.1 Create Firebase Project

1. **Go to Firebase Console**: https://console.firebase.google.com/
2. **Click "Create a project"**
3. **Enter project name**: `eventhub` (or your preferred name)
4. **Disable Google Analytics** (not needed for this project)
5. **Click "Create project"**

#### 4.2 Enable Authentication

1. **In Firebase Console**, click on **"Authentication"** in the left menu
2. **Click "Get started"**
3. **Go to "Sign-in method" tab**
4. **Click on "Email/Password"**
5. **Enable "Email/Password"** (first toggle)
6. **Click "Save"**

#### 4.3 Get Firebase Configuration

1. **Click the gear icon** next to "Project Overview"
2. **Select "Project settings"**
3. **Scroll down to "Your apps"** section
4. **Click "Web" icon** (</>) to add a web app
5. **Enter app nickname**: `EventHub Web App`
6. **Click "Register app"**
7. **Copy the Firebase config object**

It will look like this:
```javascript
const firebaseConfig = {
  apiKey: "AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXX",
  authDomain: "your-project.firebaseapp.com",
  projectId: "your-project-id",
  storageBucket: "your-project.appspot.com",
  messagingSenderId: "123456789",
  appId: "1:123456789:web:abcdefghijklmnop"
};
```

#### 4.4 Get Web API Key

1. **Still in Project Settings**
2. **Go to "General" tab**
3. **In "Web API Key" section**, copy the key

#### 4.5 Update Configuration File

Open `firebase_config.json` in your project folder and update it:

```json
{
  "firebase_config": {
    "apiKey": "YOUR_API_KEY_FROM_STEP_4.3",
    "authDomain": "your-project-id.firebaseapp.com",
    "projectId": "your-project-id",
    "appId": "YOUR_APP_ID_FROM_STEP_4.3"
  },
  "admin_emails": [
    "admin@example.com",
    "your-email@gmail.com"
  ],
  "firebase_web_api_key": "YOUR_WEB_API_KEY_FROM_STEP_4.4"
}
```

**Important Notes:**
- Replace `YOUR_API_KEY_FROM_STEP_4.3` with the actual `apiKey` from Firebase config
- Replace `your-project-id` with your actual Firebase project ID
- Replace `YOUR_APP_ID_FROM_STEP_4.3` with the actual `appId` from Firebase config
- Replace `YOUR_WEB_API_KEY_FROM_STEP_4.4` with the Web API Key
- Add your email to `admin_emails` to get admin access

### Step 5: Initialize Database

Run the database initialization script to create tables and sample data:

```bash
python database.py
```

You should see: `Database initialized successfully!`

### Step 6: Run the Application

```bash
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

### Step 7: Open in Browser

Open your web browser and go to: **http://localhost:5000**

You should see the EventHub landing page! 🎉

## 🧪 Testing the Setup

### Test User Registration

1. **Click "Register"** on the homepage
2. **Enter your email and password** (minimum 6 characters)
3. **Complete registration**
4. **Fill in your profile** (name, phone)
5. **You should be redirected to the user dashboard**

### Test Admin Access

1. **Make sure your email is in `admin_emails`** in `firebase_config.json`
2. **Register/Login with that email**
3. **You should be redirected to admin dashboard**
4. **Try creating a new event**

### Test Event Booking

1. **Login as a regular user** (not admin)
2. **Go to "Events" section**
3. **Click on any event to view details**
4. **Click "Book Now"**
5. **Check "My Bookings" to see your booking**

## 🔧 Troubleshooting

### Common Issues and Solutions

#### Issue: "Firebase authentication error"
**Solution:**
- Double-check your `firebase_config.json` file
- Ensure Email/Password authentication is enabled in Firebase Console
- Verify your Web API Key is correct

#### Issue: "Database initialization failed"
**Solution:**
```bash
# Delete the database file and recreate
del database.sqlite3  # Windows
rm database.sqlite3   # macOS/Linux
python database.py
```

#### Issue: "Module not found" errors
**Solution:**
```bash
# Make sure virtual environment is activated
# Windows
eventhub_env\Scripts\activate
# macOS/Linux  
source eventhub_env/bin/activate

# Reinstall requirements
pip install -r requirements.txt
```

#### Issue: "Permission denied" on Windows
**Solution:**
- Run Command Prompt as Administrator
- Or use PowerShell instead of Command Prompt

#### Issue: Port 5000 already in use
**Solution:**
Edit `app.py` and change the port:
```python
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)  # Changed from 5000 to 8000
```
Then access: http://localhost:8000

#### Issue: Images not displaying
**Solution:**
The sample events reference images that don't exist. Either:
1. Add images to `static/images/` folder, or
2. Update event records in database to remove image references

### Debug Mode

If you encounter issues, you can run in debug mode to see detailed error messages:

```bash
export FLASK_DEBUG=1  # macOS/Linux
set FLASK_DEBUG=1     # Windows
python app.py
```

### Check Logs

Error messages will appear in the terminal where you ran `python app.py`. Check these for specific error details.

## 🔒 Security Notes

### For Production Deployment

1. **Change Secret Key**:
   ```python
   app.config['SECRET_KEY'] = 'your-super-secret-production-key'
   ```

2. **Disable Debug Mode**:
   ```python
   app.run(debug=False)
   ```

3. **Use Environment Variables**:
   ```python
   import os
   app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'fallback-secret')
   ```

4. **Firebase Security Rules**: Configure proper security rules in Firebase Console

5. **HTTPS**: Use HTTPS in production

## 📂 File Structure Verification

After setup, your project should have this structure:

```
Event Management System/
├── app.py                    ✓ Main Flask app
├── database.py              ✓ Database operations
├── database.sqlite3         ✓ SQLite database (created after running database.py)
├── firebase_config.json     ✓ Firebase configuration
├── requirements.txt         ✓ Python dependencies
├── blueprints/
│   ├── auth.py             ✓ Authentication routes
│   ├── admin.py            ✓ Admin routes
│   └── user.py             ✓ User routes
├── static/
│   ├── css/
│   │   └── main.css        ✓ Styles
│   ├── js/
│   │   └── main.js         ✓ JavaScript
│   └── images/             ✓ Image uploads (may be empty initially)
└── templates/
    ├── base.html           ✓ Base template
    ├── index.html          ✓ Landing page
    ├── home.html           ✓ Public home
    ├── auth/               ✓ Auth templates
    ├── admin/              ✓ Admin templates
    └── user/               ✓ User templates
```

## 🎯 Next Steps

After successful setup:

1. **Customize the design** - Edit CSS/HTML templates
2. **Add more features** - Extend functionality
3. **Add real images** - Replace placeholder image paths
4. **Configure email notifications** - Add email service
5. **Set up production deployment** - Deploy to cloud service

## 📞 Support

If you're still having issues after following this guide:

1. **Check the console/terminal output** for specific error messages
2. **Verify all prerequisites** are installed correctly
3. **Double-check Firebase configuration** - this is the most common issue
4. **Try the troubleshooting steps** above
5. **Create a GitHub issue** with detailed error information

---

**Congratulations!** 🎉 If you've made it this far, EventHub should be running successfully on your system. Enjoy exploring and customizing your event management platform!