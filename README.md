# Library Management Web Application

Server-rendered Flask app with JWT-based authentication (JWT stored in cookies) and role-based authorization (admin/member). Uses SQLite (raw SQL) for persistence.

Setup

1. Create virtualenv and install:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. Run the app:
```bash
python app.py
```

Database

- `library.db` will be created automatically on first run.
- Default admin seeded: username `admin`, password `adminpass`.

Auth & Authorization

- Passwords hashed with `bcrypt`.
- JWT issued on login and stored in secure cookie (for dev `JWT_COOKIE_CSRF_PROTECT` disabled).
- Role-based access enforced server-side via decorator `role_required(role)`.

Project structure

- `app.py` – app factory and blueprint registration
- `auth.py` – login/register/logout and role helper
- `admin.py`, `member.py` – blueprints
- `database.py` – raw SQL helpers and init
- `templates/` – Jinja2 templates
