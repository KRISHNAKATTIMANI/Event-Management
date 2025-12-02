# 🔌 EventHub API Documentation

Comprehensive API documentation for the EventHub Event Management System.

## 📋 Table of Contents

- [Authentication](#authentication)
- [Error Handling](#error-handling)
- [Rate Limiting](#rate-limiting)
- [Authentication Endpoints](#authentication-endpoints)
- [Admin Endpoints](#admin-endpoints)
- [User Endpoints](#user-endpoints)
- [Public Endpoints](#public-endpoints)
- [Firebase Integration](#firebase-integration)

## 🔐 Authentication

EventHub uses Firebase Authentication for user management and Flask sessions for maintaining user state.

### Authentication Flow

1. **User Registration/Login**: Client sends credentials to Firebase Auth
2. **Token Validation**: Server validates Firebase ID token
3. **Session Creation**: Server creates Flask session with user data
4. **Role Assignment**: System assigns admin/user role based on email
5. **Request Authorization**: Subsequent requests use session data

### Headers

```http
Content-Type: application/json
X-Requested-With: XMLHttpRequest
```

## ⚠️ Error Handling

### HTTP Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `500` - Internal Server Error

### Error Response Format

```json
{
    "error": {
        "code": "INVALID_REQUEST",
        "message": "The request is invalid",
        "details": "Email field is required"
    }
}
```

## 🚦 Rate Limiting

Currently no rate limiting is implemented. For production deployment, consider implementing:
- 100 requests per minute per IP
- 1000 requests per hour per authenticated user

---

## 🔑 Authentication Endpoints

### Login

```http
POST /auth/login
```

**Description**: Authenticate user with Firebase and create session.

**Request Body**:
```json
{
    "email": "user@example.com",
    "password": "password123"
}
```

**Response**:
```json
{
    "success": true,
    "message": "Login successful",
    "user": {
        "id": 1,
        "name": "John Doe",
        "email": "user@example.com",
        "role": "user"
    },
    "redirect": "/user/dashboard"
}
```

**Errors**:
- `400` - Missing email or password
- `401` - Invalid credentials
- `500` - Firebase authentication error

---

### Register

```http
POST /auth/register
```

**Description**: Register new user with Firebase.

**Request Body**:
```json
{
    "email": "newuser@example.com",
    "password": "password123",
    "confirm_password": "password123"
}
```

**Response**:
```json
{
    "success": true,
    "message": "Account created successfully",
    "redirect": "/auth/complete-profile"
}
```

**Errors**:
- `400` - Validation errors (passwords don't match, weak password)
- `409` - Email already exists
- `500` - Firebase registration error

---

### Complete Profile

```http
POST /auth/complete-profile
```

**Description**: Complete user profile after registration.

**Request Body**:
```json
{
    "name": "John Doe",
    "phone": "+1234567890"
}
```

**Response**:
```json
{
    "success": true,
    "message": "Profile completed successfully",
    "user_id": 1
}
```

---

### Forgot Password

```http
POST /auth/forgot-password
```

**Description**: Send password reset email via Firebase.

**Request Body**:
```json
{
    "email": "user@example.com"
}
```

**Response**:
```json
{
    "success": true,
    "message": "Password reset email sent"
}
```

---

### Logout

```http
GET /auth/logout
```

**Description**: Clear user session and logout.

**Response**: Redirect to home page with success message.

---

## 👑 Admin Endpoints

*All admin endpoints require admin authentication.*

### Admin Dashboard

```http
GET /admin/dashboard
```

**Description**: Get admin dashboard with statistics.

**Response**:
```json
{
    "stats": {
        "total_users": 150,
        "total_events": 25,
        "total_bookings": 380,
        "pending_bookings": 12
    },
    "recent_bookings": [...],
    "upcoming_events": [...]
}
```

---

### List Events

```http
GET /admin/events
```

**Description**: Get all events for admin management.

**Response**:
```json
{
    "events": [
        {
            "id": 1,
            "title": "Tech Conference 2025",
            "description": "Annual technology conference",
            "date": "2025-12-15",
            "time": "09:00",
            "location": "Tech Center, Mumbai",
            "price": 1500.00,
            "capacity": 200,
            "image": "/static/images/events/tech-conf.jpg",
            "status": "active"
        }
    ]
}
```

---

### Create Event

```http
POST /admin/events/add
```

**Description**: Create a new event.

**Request Body** (multipart/form-data):
```
title: "New Event"
description: "Event description"
date: "2025-12-20"
time: "18:00"
location: "Event Venue"
price: 500.00
capacity: 100
image: [file]
```

**Response**:
```json
{
    "success": true,
    "message": "Event created successfully",
    "event_id": 26
}
```

---

### Update Event

```http
POST /admin/events/edit/{event_id}
```

**Description**: Update existing event.

**Request Body**: Same as create event.

**Response**:
```json
{
    "success": true,
    "message": "Event updated successfully"
}
```

---

### Delete Event

```http
GET /admin/events/delete/{event_id}
```

**Description**: Soft delete event (set status to inactive).

**Response**: Redirect with success message.

---

### List Bookings

```http
GET /admin/bookings
```

**Description**: Get all bookings for management.

**Response**:
```json
{
    "bookings": [
        {
            "id": 1,
            "user_name": "John Doe",
            "user_email": "john@example.com",
            "event_title": "Tech Conference 2025",
            "event_date": "2025-12-15",
            "status": "pending",
            "booking_date": "2025-11-28T10:30:00"
        }
    ]
}
```

---

### Approve Booking

```http
GET /admin/bookings/approve/{booking_id}
```

**Description**: Approve a pending booking.

**Response**: Redirect with success message.

---

### Reject Booking

```http
GET /admin/bookings/reject/{booking_id}
```

**Description**: Reject a pending booking.

**Response**: Redirect with success message.

---

### List Users

```http
GET /admin/users
```

**Description**: Get all registered users.

**Response**:
```json
{
    "users": [
        {
            "id": 1,
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1234567890",
            "created_at": "2025-11-01T09:00:00",
            "total_bookings": 5
        }
    ]
}
```

---

### API Statistics

```http
GET /admin/api/stats
```

**Description**: Get dashboard statistics in JSON format.

**Response**:
```json
{
    "stats": {
        "total_users": 150,
        "total_events": 25,
        "total_bookings": 380,
        "pending_bookings": 12
    },
    "monthly_bookings": [
        {"month": "2025-01", "bookings": 45},
        {"month": "2025-02", "bookings": 52}
    ],
    "popular_events": [
        {"event": "Tech Conference", "bookings": 89},
        {"event": "Music Festival", "bookings": 76}
    ]
}
```

---

## 👤 User Endpoints

*All user endpoints require user authentication.*

### User Dashboard

```http
GET /user/dashboard
```

**Description**: Get user dashboard with personal statistics.

**Response**:
```json
{
    "user_stats": {
        "total_bookings": 5,
        "approved_bookings": 4,
        "pending_bookings": 1
    },
    "recent_bookings": [...],
    "upcoming_events": [...]
}
```

---

### List Available Events

```http
GET /user/events
```

**Query Parameters**:
- `search` (optional) - Search query
- `date` (optional) - Date filter (today, week, month)
- `price` (optional) - Price filter (free, under500, under1000, over1000)

**Example**:
```http
GET /user/events?search=tech&date=week&price=under1000
```

**Response**:
```json
{
    "events": [
        {
            "id": 1,
            "title": "Tech Conference 2025",
            "description": "Annual technology conference",
            "date": "2025-12-15",
            "time": "09:00",
            "location": "Tech Center, Mumbai",
            "price": 1500.00,
            "capacity": 200,
            "image": "/static/images/events/tech-conf.jpg"
        }
    ],
    "filters": {
        "search": "tech",
        "date": "week",
        "price": "under1000"
    }
}
```

---

### Get Event Details

```http
GET /user/events/{event_id}
```

**Description**: Get detailed information about a specific event.

**Response**:
```json
{
    "event": {
        "id": 1,
        "title": "Tech Conference 2025",
        "description": "Detailed event description...",
        "date": "2025-12-15",
        "time": "09:00",
        "location": "Tech Center, Mumbai",
        "price": 1500.00,
        "capacity": 200,
        "image": "/static/images/events/tech-conf.jpg"
    },
    "existing_booking": null,
    "booking_count": 45,
    "availability": "available"
}
```

---

### Book Event

```http
POST /user/events/{event_id}/book
```

**Description**: Book an event for the authenticated user.

**Request Body**:
```json
{
    "notes": "Special dietary requirements: vegetarian"
}
```

**Response**:
```json
{
    "success": true,
    "message": "Event booked successfully",
    "booking_id": 156,
    "status": "pending"
}
```

**Errors**:
- `400` - Already booked or event full
- `404` - Event not found
- `409` - Event at capacity

---

### List User Bookings

```http
GET /user/bookings
```

**Description**: Get all bookings for the authenticated user.

**Response**:
```json
{
    "bookings": [
        {
            "id": 1,
            "event_title": "Tech Conference 2025",
            "event_date": "2025-12-15",
            "event_time": "09:00",
            "location": "Tech Center, Mumbai",
            "price": 1500.00,
            "status": "approved",
            "booking_date": "2025-11-28T10:30:00",
            "notes": "Vegetarian meal requested"
        }
    ]
}
```

---

### Cancel Booking

```http
GET /user/bookings/{booking_id}/cancel
```

**Description**: Cancel a user's booking.

**Response**: Redirect with success message.

**Errors**:
- `404` - Booking not found
- `403` - Cannot cancel (already cancelled/rejected)

---

### Update Profile

```http
POST /user/profile
```

**Description**: Update user profile information.

**Request Body**:
```json
{
    "name": "John Doe Updated",
    "phone": "+1234567890"
}
```

**Response**:
```json
{
    "success": true,
    "message": "Profile updated successfully"
}
```

---

### Search Events

```http
GET /user/search?q={query}
```

**Description**: Search events by title, description, or location.

**Response**: Same format as List Available Events.

---

### API - Get Events

```http
GET /user/api/events
```

**Description**: Get events in JSON format for AJAX calls.

**Response**: JSON array of events.

---

### API - Get User Bookings

```http
GET /user/api/bookings
```

**Description**: Get user bookings in JSON format.

**Response**: JSON array of bookings.

---

## 🌐 Public Endpoints

### Home Page

```http
GET /
```

**Description**: Landing page with featured events.

---

### Public Events

```http
GET /home
```

**Description**: Public events listing page.

**Response**: HTML page with upcoming events preview.

---

## 🔥 Firebase Integration

### Firebase Auth REST API Endpoints Used

#### Sign Up
```http
POST https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={API_KEY}
```

#### Sign In
```http
POST https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={API_KEY}
```

#### Password Reset
```http
POST https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode?key={API_KEY}
```

#### Token Verification
```http
POST https://identitytoolkit.googleapis.com/v1/accounts:lookup?key={API_KEY}
```

### Firebase Configuration

The system uses Firebase configuration stored in `firebase_config.json`:

```json
{
    "firebase_config": {
        "apiKey": "your-api-key",
        "authDomain": "your-project.firebaseapp.com",
        "projectId": "your-project-id",
        "appId": "your-app-id"
    },
    "admin_emails": ["admin@example.com"],
    "firebase_web_api_key": "your-web-api-key"
}
```

---

## 📝 Notes

1. **Session Management**: The system uses Flask sessions to store user authentication state.

2. **Role-Based Access**: Admin access is determined by checking if the user's email is in the `admin_emails` list.

3. **File Uploads**: Event images are stored in `/static/images/events/` directory.

4. **Database**: SQLite3 is used for data storage with foreign key constraints.

5. **Security**: All user inputs are validated and sanitized before database operations.

6. **Error Handling**: Comprehensive error handling with user-friendly messages.

---

**API Version**: 1.0  
**Last Updated**: November 28, 2025  
**Base URL**: `http://localhost:5000` (development)