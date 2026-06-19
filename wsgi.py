"""WSGI entry point for production servers like gunicorn (ADR-001 negative note).

Run in production:  gunicorn 'wsgi:app'
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
