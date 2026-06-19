# FitZone Gym — Membership Login Service

A lightweight Flask web application providing user registration and login for
gym membership, built per the agreed Architecture Decision Records (ADRs).

## Tech Stack (from ADRs)

| Concern            | Choice                         | ADR     |
|--------------------|--------------------------------|---------|
| Web framework      | **Flask** (Python)             | ADR-001 |
| Persistent storage | **SQLite** (file-based)        | ADR-002 |
| Password hashing   | **bcrypt**                     | ADR-003 |
| Session management | **Flask signed-cookie sessions** | ADR-004 |

## Project Structure

```
.
├── app/
│   ├── __init__.py        # Application factory
│   ├── db.py              # SQLite connection + init-db CLI
│   ├── schema.sql         # users table
│   ├── models/
│   │   └── user.py        # User model + bcrypt helpers
│   ├── routes/
│   │   └── auth.py        # register / login / logout / dashboard
│   ├── templates/         # Jinja2 templates
│   └── static/css/        # Stylesheet
├── config.py              # Dev/Test/Prod configuration
├── wsgi.py                # Production entry point (gunicorn)
├── tests/                 # pytest suite
├── requirements.txt
└── Dockerfile
```

## Getting Started (Local Development)

```bash
# 1. Create & activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env             # then edit SECRET_KEY

# 4. Initialise the SQLite database
flask --app app init-db

# 5. Run the development server
flask --app app run --debug
```

Visit <http://localhost:5000/> — you'll be redirected to the login page.
Use **Register here** to create an account, then log in.

## Running Tests

```bash
pytest -q
```

## Production

```bash
docker build -t fitzone-login .
docker run -p 5000:5000 -e SECRET_KEY=$(openssl rand -hex 32) fitzone-login
```

The container initialises the schema and serves the app with gunicorn.

## Security Notes

- Passwords are hashed with bcrypt (configurable cost via `BCRYPT_ROUNDS`).
- Sessions use Flask's signed cookies; `SESSION_COOKIE_SECURE` is enabled in
  production (requires HTTPS).
- Always set a strong, random `SECRET_KEY` in production.
