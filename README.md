# PeopleLaw AI

"Know Your Rights. Get Justice."

PeopleLaw AI is a full-stack AI-powered Indian Legal Consultation Web Application.
Due to environment constraints (missing Node.js/Java), this project was built using:
- **Backend:** Python Flask + SQLAlchemy
- **Frontend:** HTML, CSS (Custom Design System), JavaScript (Vanilla)
- **Database:** SQLite (local fallback to avoid MySQL setup overhead, configurable via `.env`)
- **AI Integration:** Google Gemini API

## Setup Instructions

### 1. Create a virtual environment (Optional but recommended)
```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your Gemini API key:
```bash
copy .env.example .env
```
Open `.env` and add your `GEMINI_API_KEY`. Without it, the app uses keyword-based mock responses.

### 4. Run the application
```bash
python app.py
```
The application will start at `http://localhost:5000`. The database and seed data (categories, laws, and admin user) are created automatically on the first run.

## Features Included
- AI legal problem analysis returning act name, sections, rights, and action steps
- Modern UI with dark/light mode toggle
- Registration and Login with JWT authentication
- Citizen dashboard to view query history
- Admin dashboard to view stats
- Categories, example queries, and typing placeholder animations

## Default Admin Credentials
- **Email:** admin@peoplelaw.ai
- **Password:** Admin@123
