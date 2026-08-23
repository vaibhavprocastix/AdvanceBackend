import pytest
from werkzeug.security import generate_password_hash
from app import app
from db import db, User


@pytest.fixture
def test_client():
    """Configures the Flask app for testing with an in-memory SQLite database."""
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.session.remove()
            db.drop_all()


# --- Test Cases ---

def test_signup_success(test_client):
    """Test successful user registration with valid payload."""
    payload = {
        "email": "newuser@example.com",
        "password": "Password123!",
        "role": "user",
    }
    response = test_client.post("/api/signup", json=payload)

    assert response.status_code == 201
    data = response.get_json()
    assert data["status"] == "success"
    assert data["message"] == "signup successful"


def test_signup_validation_failure(test_client):
    """Test Marshmallow validation rejecting invalid email and short password."""
    payload = {
        "email": "invalid-email-format",
        "password": "short",
    }
    response = test_client.post("/api/signup", json=payload)

    assert response.status_code == 400
    data = response.get_json()
    assert data["code"] == "VALIDATION_ERROR"
    assert "email" in data["details"]
    assert "password" in data["details"]


def test_signup_duplicate_email_conflict(test_client):
    """Test that signing up with an existing email raises ConflictError (409)."""
    payload = {
        "email": "existing@example.com",
        "password": "Password123!",
    }

    test_client.post("/api/signup", json=payload)
    response = test_client.post("/api/signup", json=payload)

    assert response.status_code == 409
    data = response.get_json()
    assert data["code"] == "CONFLICT"
    assert data["error"] == "Email already registered"


def test_login_success(test_client):
    """Test successful login with valid credentials."""
    hashed_pw = generate_password_hash("SecretPass123!")
    user = User(email="loginuser@example.com", password=hashed_pw, role="user")

    with test_client.application.app_context():
        db.session.add(user)
        db.session.commit()

    payload = {
        "email": "loginuser@example.com",
        "password": "SecretPass123!",
    }
    response = test_client.post("/api/login", json=payload)

    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "success"
    assert data["user"]["email"] == "loginuser@example.com"


def test_login_invalid_credentials(test_client):
    """Test login failure with wrong password raises UnauthorizedError (401)."""
    hashed_pw = generate_password_hash("SecretPass123!")
    user = User(email="loginuser@example.com", password=hashed_pw)

    with test_client.application.app_context():
        db.session.add(user)
        db.session.commit()

    payload = {
        "email": "loginuser@example.com",
        "password": "WrongPassword!",
    }
    response = test_client.post("/api/login", json=payload)

    assert response.status_code == 401
    data = response.get_json()
    assert data["code"] == "UNAUTHORIZED"
    assert data["error"] == "Invalid email or password"


def test_admin_dashboard_unauthorized(test_client):
    """Test RBAC protection rejecting unauthenticated request to admin dashboard."""
    response = test_client.get("/api/admin/dashboard")

    assert response.status_code == 401
    data = response.get_json()
    assert data["code"] == "UNAUTHORIZED"

def test_login_returns_jwt_and_cookie(test_client):
    # Seed user
    hashed_pw = generate_password_hash("SecretPass123!")
    user = User(email="jwtuser@example.com", password=hashed_pw, role="user")
    with test_client.application.app_context():
        db.session.add(user)
        db.session.commit()

    payload = {"email": "jwtuser@example.com", "password": "SecretPass123!"}
    response = test_client.post("/api/login", json=payload)

    assert response.status_code == 200
    data = response.get_json()
    assert "access_token" in data
    assert data["user"]["email"] == "jwtuser@example.com"
    # Check that refresh token cookie was set in the response headers
    assert any("refresh_token_cookie" in cookie for cookie in response.headers.getlist("Set-Cookie"))


def test_admin_dashboard_with_jwt(test_client):
    # Seed admin user
    hashed_pw = generate_password_hash("AdminPass123!")
    admin = User(email="admin@example.com", password=hashed_pw, role="admin")
    with test_client.application.app_context():
        db.session.add(admin)
        db.session.commit()

    # Login to acquire token
    login_res = test_client.post("/api/login", json={"email": "admin@example.com", "password": "AdminPass123!"})
    token = login_res.get_json()["access_token"]

    # Access protected route with Bearer header
    headers = {"Authorization": f"Bearer {token}"}
    response = test_client.get("/api/admin/dashboard", headers=headers)
    assert response.status_code == 200
    assert "users" in response.get_json()