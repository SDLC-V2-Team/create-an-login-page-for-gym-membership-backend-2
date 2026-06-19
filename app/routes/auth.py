"""Authentication routes (ADR-001 + ADR-004).

Handles registration, login, logout and a simple protected dashboard. Login
state is tracked using Flask's signed-cookie server session (ADR-004).
"""
import functools

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.models.user import User

auth_bp = Blueprint("auth", __name__)


def login_required(view):
    """Decorator that redirects anonymous users to the login page."""

    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if session.get("user_id") is None:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view(**kwargs)

    return wrapped_view


@auth_bp.route("/")
def index():
    """Root redirects to dashboard if logged in, otherwise to login."""
    if session.get("user_id"):
        return redirect(url_for("auth.dashboard"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/register", methods=("GET", "POST"))
def register():
    """Create a new gym membership account."""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        error = None
        if not username:
            error = "Username is required."
        elif not email:
            error = "Email is required."
        elif not password:
            error = "Password is required."
        elif len(password) < 8:
            error = "Password must be at least 8 characters."

        if error is None:
            try:
                User.create(username, email, password)
            except ValueError as exc:
                error = str(exc)
            else:
                flash("Registration successful. Please log in.", "success")
                return redirect(url_for("auth.login"))

        flash(error, "error")

    return render_template("register.html")


@auth_bp.route("/login", methods=("GET", "POST"))
def login():
    """Authenticate a member and establish a session."""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.get_by_username(username)
        if user is None or not user.check_password(password):
            flash("Invalid username or password.", "error")
            return render_template("login.html")

        # Establish signed-cookie session (ADR-004).
        session.clear()
        session["user_id"] = user.id
        session["username"] = user.username
        session.permanent = True
        flash(f"Welcome back, {user.username}!", "success")
        return redirect(url_for("auth.dashboard"))

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    """Clear the session and log the user out."""
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/dashboard")
@login_required
def dashboard():
    """Simple authenticated landing page."""
    return render_template("dashboard.html", username=session.get("username"))
