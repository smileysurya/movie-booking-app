# 🎬 Movie Ticket Booking System

A Django REST API for booking movie tickets with JWT authentication, built with Django REST Framework.

## 📋 Table of Contents
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Installation & Setup](#installation--setup)
- [API Documentation](#api-documentation)
- [API Endpoints](#api-endpoints)
- [Usage Examples](#usage-examples)
- [Business Rules](#business-rules)
- [Project Structure](#project-structure)

---

## ✨ Features

- 🔐 **JWT Authentication** - Secure user authentication using JSON Web Tokens
- 🎥 **Movie Management** - Browse available movies
- 🎭 **Show Listings** - View show timings for each movie
- 🎫 **Seat Booking** - Book specific seats for shows
- 📝 **Booking Management** - View and cancel your bookings
- 🚫 **Booking Validation** - Prevents double booking and overbooking
- 📚 **Swagger Documentation** - Interactive API documentation
- 🔒 **Security** - Users can only manage their own bookings

---

## 🛠 Tech Stack

- **Python** 3.8+
- **Django** 5.2.8
- **Django REST Framework** - RESTful API development
- **djangorestframework-simplejwt** - JWT authentication
- **drf-yasg** - Swagger/OpenAPI documentation
- **SQLite** - Database (default)

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone the Repository
```bash
git clone <your-repository-url>
cd movie_booking
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 5: Create Sample Data (Optional but Recommended)
```bash
python manage.py shell
```

Then paste this code:
```python
from api.models import Movie, Show
from datetime import datetime, timedelta
from django.utils import timezone

# Create movies
m1 = Movie.objects.create(title="Inception", duration_minutes=148)
m2 = Movie.objects.create(title="Interstellar", duration_minutes=169)

# Create shows
Show.objects.create(
    movie=m1, 
    screen_name="Screen 1", 
    date_time=timezone.now() + timedelta(days=1), 
    total_seats=50
)
Show.objects.create(
    movie=m2, 
    screen_name="Screen 2", 
    date_time=timezone.now() + timedelta(days=2), 
    total_seats=60
)

exit()
```

### Step 6: Run the Development Server
```bash
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000/`

---

## 📚 API Documentation

### Swagger UI
Interactive API documentation is available at:
```
http://127.0.0.1:8000/swagger/
```

The Swagger UI provides:
- Complete API endpoint documentation
- Request/response schemas
- Interactive testing interface
- Authentication support

---

## 🔗 API Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/signup/` | Register a new user | ❌ No |
| POST | `/api/login/` | Login and get JWT tokens | ❌ No |
| GET | `/api/movies/` | List all movies | ❌ No |
| GET | `/api/movies/{id}/shows/` | List shows for a movie | ❌ No |
| POST | `/api/shows/{id}/book/` | Book a seat | ✅ Yes |
| GET | `/api/my-bookings/` | View your bookings | ✅ Yes |
| POST | `/api/bookings/{id}/cancel/` | Cancel a booking | ✅ Yes |

---

## 📖 Usage Examples

### 1. Register a New User

**Endpoint:** `POST /api/signup/`

**Request Body:**
```json
{
  "username": "john_doe",
  "password": "securepass123",
  "email": "john@example.com"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com"
}
```

---

### 2. Login and Get JWT Token

**Endpoint:** `POST /api/login/`

**Request Body:**
```json
{
  "username": "john_doe",
  "password": "securepass123"
}
```

**Response (200 OK):**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**💡 Important:** Copy the `access` token - you'll need it for authenticated requests!

---

### 3. Using JWT Token in Requests

For all protected endpoints, include the JWT token in the Authorization header:

**Header:**
```
Authorization: Bearer <your_access_token>
```

**Example using curl:**
```bash
curl -X GET http://127.0.0.1:8000/api/my-bookings/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..."
```

**Example using Swagger:**
1. Click the **"Authorize"** button (🔓 icon)
2. Enter: `Bearer <your_access_token>`
3. Click "Authorize"
4. Now you can test protected endpoints

---

### 4. List All Movies

**Endpoint:** `GET /api/movies/`

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "title": "Inception",
    "duration_minutes": 148
  },
  {
    "id": 2,
    "title": "Interstellar",
    "duration_minutes": 169
  }
]
```

---

### 5. View Shows for a Movie

**Endpoint:** `GET /api/movies/1/shows/`

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "movie": 1,
    "movie_title": "Inception",
    "screen_name": "Screen 1",
    "date_time": "2025-11-24T10:00:00Z",
    "total_seats": 50,
    "available_seats": 45
  }
]
```

---

### 6. Book a Seat

**Endpoint:** `POST /api/shows/1/book/`

**Headers:**
```
Authorization: Bearer <your_access_token>
```

**Request Body:**
```json
{
  "seat_number": 15
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "user": 1,
  "show": 1,
  "seat_number": 15,
  "status": "booked",
  "created_at": "2025-11-23T12:30:00Z",
  "show_details": {
    "id": 1,
    "movie_title": "Inception",
    "screen_name": "Screen 1",
    "date_time": "2025-11-24T10:00:00Z"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Seat already booked"
}
```

---

### 7. View My Bookings

**Endpoint:** `GET /api/my-bookings/`

**Headers:**
```
Authorization: Bearer <your_access_token>
```

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "user": 1,
    "show": 1,
    "seat_number": 15,
    "status": "booked",
    "created_at": "2025-11-23T12:30:00Z",
    "show_details": {
      "movie_title": "Inception",
      "screen_name": "Screen 1",
      "date_time": "2025-11-24T10:00:00Z"
    }
  }
]
```

---

### 8. Cancel a Booking

**Endpoint:** `POST /api/bookings/1/cancel/`

**Headers:**
```
Authorization: Bearer <your_access_token>
```

**Response (200 OK):**
```json
{
  "message": "Booking cancelled successfully"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Booking already cancelled"
}
```

---

## 🔒 Business Rules

### Booking Rules
1. **No Double Booking** - A seat cannot be booked twice for the same show
2. **No Overbooking** - Total bookings cannot exceed the show's seat capacity
3. **Seat Validation** - Seat numbers must be between 1 and `total_seats`
4. **Authentication Required** - Booking operations require a valid JWT token

### Cancellation Rules
1. **Own Bookings Only** - Users can only cancel their own bookings
2. **Seat Release** - Cancelled bookings free up the seat for others
3. **No Double Cancellation** - Cannot cancel an already cancelled booking

### Security Rules
1. **JWT Expiry** - Access tokens expire after 24 hours (configurable)
2. **Password Security** - Passwords are hashed and never returned in responses
3. **User Isolation** - Users cannot view or modify other users' bookings

---

## 📁 Project Structure

```
movie_booking/
├── api/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py          # Database models (Movie, Show, Booking)
│   ├── serializers.py     # DRF serializers
│   ├── views.py           # API views and endpoints
│   ├── urls.py            # API URL routing
│   └── tests.py
├── movie_booking/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py        # Django settings
│   ├── urls.py            # Main URL configuration
│   └── wsgi.py
├── db.sqlite3             # SQLite database
├── manage.py
├── requirements.txt       # Python dependencies
└── README.md
```

---

## 🗄️ Database Models

### Movie
- `id` - Primary key
- `title` - Movie title (CharField)
- `duration_minutes` - Duration in minutes (IntegerField)

### Show
- `id` - Primary key
- `movie` - Foreign key to Movie
- `screen_name` - Screen name (CharField)
- `date_time` - Show date and time (DateTimeField)
- `total_seats` - Total available seats (IntegerField)

### Booking
- `id` - Primary key
- `user` - Foreign key to User
- `show` - Foreign key to Show
- `seat_number` - Booked seat number (IntegerField)
- `status` - Booking status: 'booked' or 'cancelled' (CharField)
- `created_at` - Timestamp (DateTimeField)
- **Constraint:** Unique together: (show, seat_number, status='booked')

---

## 🧪 Testing the API

### Using Swagger UI (Recommended)
1. Navigate to `http://127.0.0.1:8000/swagger/`
2. Test each endpoint interactively
3. Use the "Authorize" button to add your JWT token

### Using curl

**Signup:**
```bash
curl -X POST http://127.0.0.1:8000/api/signup/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test123","email":"test@test.com"}'
```

**Login:**
```bash
curl -X POST http://127.0.0.1:8000/api/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test123"}'
```

**Book Seat:**
```bash
curl -X POST http://127.0.0.1:8000/api/shows/1/book/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{"seat_number":5}'
```

### Using Python Requests
```python
import requests

# Login
response = requests.post('http://127.0.0.1:8000/api/login/', 
    json={'username': 'test', 'password': 'test123'})
token = response.json()['access']

# Book seat
response = requests.post('http://127.0.0.1:8000/api/shows/1/book/',
    json={'seat_number': 5},
    headers={'Authorization': f'Bearer {token}'})
print(response.json())
```

---

## 🔧 Configuration

### JWT Settings
Modify in `movie_booking/settings.py`:

```python
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=1),  # Token expiry time
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
}
```

### Database
Default: SQLite (`db.sqlite3`)

To use PostgreSQL or MySQL, update `DATABASES` in `settings.py`

---

## 🐛 Troubleshooting

### Issue: "Authentication credentials were not provided"
**Solution:** Make sure you've included the JWT token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

### Issue: "Seat already booked"
**Solution:** The seat is already taken. Try a different seat number.

### Issue: 404 errors on all endpoints
**Solution:** Make sure you're using the `/api/` prefix (e.g., `/api/movies/` not `/movies/`)

### Issue: Database errors
**Solution:** 
```bash
# Delete the database and recreate
rm db.sqlite3
python manage.py migrate
```

---

## 📝 Requirements

```txt
django>=5.2.8
djangorestframework>=3.14.0
djangorestframework-simplejwt>=5.3.0
drf-yasg>=1.21.7
```

---

## 👨‍💻 Development

### Create Superuser (for Admin Panel)
```bash
python manage.py createsuperuser
```

Access admin panel at: `http://127.0.0.1:8000/admin/`

### Run Tests
```bash
python manage.py test
```

---

## 🚀 Deployment

For production deployment:

1. **Set `DEBUG = False`** in `settings.py`
2. **Configure `ALLOWED_HOSTS`**
3. **Use a production database** (PostgreSQL recommended)
4. **Set up a production web server** (Gunicorn + Nginx)
5. **Use environment variables** for secrets
6. **Enable HTTPS**

---

## 📄 License

This project is created as part of a backend developer intern assignment.

---

## 🤝 Contributing

This is an assignment project. Contributions are not expected.

---

## 📧 Contact

For any questions or issues, please contact the repository owner.

---

## 🎉 Acknowledgments

- Built with Django and Django REST Framework
- JWT authentication via djangorestframework-simplejwt
- API documentation via drf-yasg

---

**Happy Coding! 🚀**