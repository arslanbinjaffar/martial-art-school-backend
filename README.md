# Martial Arts School Management – Python FastAPI Backend

A production-grade, asynchronous **Python (FastAPI + SQLAlchemy + Pydantic v2 + SQLite / PostgreSQL)** backend for the **Martial Arts School** platform.

---

## 🥋 Core Features

1. **Authentication & Authorization**:
   - JWT Access & Refresh Token rotation.
   - User registration (Student / School Owner / Master / Instructor).
   - OTP Generation & Verification workflow (`REGISTRATION`, `FORGETPASSWORD`, `BECOME_PROFESSIONAL`).
   - Password reset mechanism.
   - Google OAuth2 endpoint compatibility.

2. **School & Dojo Management**:
   - Create, edit, and retrieve Martial Arts Schools (`/school/create`, `/school/edit`, `/school/getById`).
   - Belt grading system options, curriculum activities, dojo facilities.
   - Stripe & GoCardless payment credential integration.

3. **Multi-Location Branches & Franchises**:
   - Full branch lifecycle management per school (`/branch/create`, `/branch/edit`, `/branch/getBySchoolId`, `/branch/delete`).
   - Multi-unit franchise management with royalty fee configurations (`/franchise/list`, `/franchise/create`).

4. **Social Newsfeed & Community**:
   - Aggregated, paginated martial arts feed (`/newsfeed/getall`).
   - Post creation with multi-image/video support, layouts, and geocoding coordinates.
   - 24-hour expiring Stories (`/story/create`, `/newsfeed/getstories`).
   - Threaded comments & replies (`/newsfeed/addcomment`, `/newsfeed/getAllComments`).
   - Instant like / unlike with real-time count tracking.
   - Follower & Following network (`/user/followto`, `/user/unfollowto`).

5. **Billing & Subscriptions**:
   - Credit card management (Stripe payment method tokenization).
   - Subscription plan charging and transaction histories.

6. **Screen Translations & App Metadata**:
   - Multi-language localization dictionary (`en`, `es`, `pt`, `ar`, `ur`) via `/translation/getScreenTranslation`.
   - Dynamic activities (Karate, Taekwondo, BJJ, Muay Thai, Boxing, etc.), facilities, and validations via `/api/getAppData`.

7. **Media Uploads**:
   - Asynchronous file handling with URL generation at `/uploads/`.

---

## 🚀 Quick Start

### 1. Setup Virtual Environment & Install Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run the Backend Server
```bash
python run.py
```
Or via Uvicorn:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The server will automatically:
- Create database tables.
- Seed martial arts activities, dojo facilities, screen translations, and a default admin user.

---

## 📖 Interactive API Documentation

- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 🧪 Running Automated Tests

```bash
pytest
```

---

## 🔗 Connecting to the Frontend (`martial-art-school`)

In your frontend (`martial-art-school/.env` or `api_urls.ts`), set:
```
REACT_APP_API_URL=http://localhost:8000/
```
