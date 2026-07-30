"""
Project Phoenix — Test Suite
23 tests covering auth, booking, email, analytics, models
"""

import pytest
import os
import sys

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ['SECRET_KEY'] = 'test-secret-key'
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
os.environ['ADMIN_EMAIL'] = 'admin@test.com'
os.environ['ADMIN_PASSWORD_HASH'] = 'pbkdf2:sha256:600000$test$test'

from app import app, db, User, Booking, PageView, AdminUser


@pytest.fixture
def client():
    """Create test client with fresh database."""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()


# ═══════════════════════════════════════════════════════════════
# TEST 1–3: HEALTH & INDEX
# ═══════════════════════════════════════════════════════════════

def test_health_endpoint(client):
    """TEST 1: Health check returns OK."""
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'ok'
    assert 'timestamp' in data


def test_index_page_loads(client):
    """TEST 2: Sales page loads successfully."""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Project Phoenix' in response.data
    assert b'Divorced at 50' in response.data


def test_index_tracks_page_view(client):
    """TEST 3: Landing page creates a PageView record."""
    response = client.get('/')
    assert response.status_code == 200
    with app.app_context():
        views = PageView.query.all()
        assert len(views) == 1
        assert views[0].page == '/'


# ═══════════════════════════════════════════════════════════════
# TEST 4–8: SUBSCRIBE / LEAD MAGNET
# ═══════════════════════════════════════════════════════════════

def test_subscribe_success(client):
    """TEST 4: Valid email subscription creates user."""
    response = client.post('/api/subscribe',
        json={'email': 'test@example.com', 'name': 'Test User', 'source': 'test'})
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] is True
    with app.app_context():
        user = User.query.filter_by(email='test@example.com').first()
        assert user is not None
        assert user.name == 'Test User'
        assert user.source == 'test'


def test_subscribe_missing_email(client):
    """TEST 5: Missing email returns error."""
    response = client.post('/api/subscribe', json={'name': 'Test'})
    assert response.status_code == 400
    data = response.get_json()
    assert data['success'] is False
    assert 'Email required' in data['error']


def test_subscribe_duplicate_email(client):
    """TEST 6: Duplicate email updates existing user."""
    client.post('/api/subscribe', json={'email': 'dup@test.com', 'name': 'First'})
    response = client.post('/api/subscribe', json={'email': 'dup@test.com', 'name': 'Updated'})
    assert response.status_code == 200
    data = response.get_json()
    assert 'welcome back' in data['message'].lower()
    with app.app_context():
        user = User.query.filter_by(email='dup@test.com').first()
        assert user.name == 'Updated'


def test_subscribe_email_normalized(client):
    """TEST 7: Email is lowercased on subscribe."""
    client.post('/api/subscribe', json={'email': 'UPPER@TEST.COM'})
    with app.app_context():
        user = User.query.filter_by(email='upper@test.com').first()
        assert user is not None


def test_subscribe_creates_page_view_link(client):
    """TEST 8: Subscribe links session page views to user."""
    with client.session_transaction() as sess:
        sess['session_id'] = 'test-session-123'
    client.get('/')
    client.post('/api/subscribe', json={'email': 'linked@test.com'})
    with app.app_context():
        user = User.query.filter_by(email='linked@test.com').first()
        views = PageView.query.filter_by(user_id=user.id).all()
        assert len(views) >= 1


# ═══════════════════════════════════════════════════════════════
# TEST 9–14: BOOKING
# ═══════════════════════════════════════════════════════════════

def test_booking_success(client):
    """TEST 9: Valid booking creates record."""
    response = client.post('/api/book', json={
        'name': 'John Doe',
        'email': 'john@example.com',
        'tier': 'coaching',
        'message': 'I need help'
    })
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] is True
    assert 'booking_id' in data
    with app.app_context():
        booking = Booking.query.get(data['booking_id'])
        assert booking.name == 'John Doe'
        assert booking.tier == 'coaching'
        assert booking.status == 'pending'


def test_booking_missing_fields(client):
    """TEST 10: Missing required fields returns error."""
    response = client.post('/api/book', json={'name': 'John'})
    assert response.status_code == 400
    data = response.get_json()
    assert data['success'] is False


def test_booking_creates_user(client):
    """TEST 11: Booking creates user if new email."""
    client.post('/api/book', json={
        'name': 'New User',
        'email': 'newuser@test.com',
        'tier': 'group'
    })
    with app.app_context():
        user = User.query.filter_by(email='newuser@test.com').first()
        assert user is not None
        assert user.name == 'New User'


def test_booking_updates_existing_user(client):
    """TEST 12: Booking updates existing user info."""
    client.post('/api/subscribe', json={'email': 'existing@test.com', 'name': 'Old Name'})
    client.post('/api/book', json={
        'name': 'New Name',
        'email': 'existing@test.com',
        'phone': '+66123456789',
        'tier': 'retreat'
    })
    with app.app_context():
        user = User.query.filter_by(email='existing@test.com').first()
        assert user.name == 'New Name'
        assert user.phone == '+66123456789'


def test_booking_with_preferred_date(client):
    """TEST 13: Booking accepts ISO date string."""
    response = client.post('/api/book', json={
        'name': 'Dated',
        'email': 'dated@test.com',
        'tier': 'discovery',
        'preferred_date': '2026-08-15T10:00:00'
    })
    assert response.status_code == 200
    with app.app_context():
        booking = Booking.query.filter_by(email='dated@test.com').first()
        assert booking.preferred_date is not None


def test_booking_invalid_date_ignored(client):
    """TEST 14: Invalid date is handled gracefully."""
    response = client.post('/api/book', json={
        'name': 'Bad Date',
        'email': 'baddate@test.com',
        'tier': 'course',
        'preferred_date': 'not-a-date'
    })
    assert response.status_code == 200
    with app.app_context():
        booking = Booking.query.filter_by(email='baddate@test.com').first()
        assert booking.preferred_date is None


# ═══════════════════════════════════════════════════════════════
# TEST 15–17: CONTACT FORM
# ═══════════════════════════════════════════════════════════════

def test_contact_success(client):
    """TEST 15: Contact form submission succeeds."""
    response = client.post('/api/contact', json={
        'name': 'Contact Test',
        'email': 'contact@test.com',
        'subject': 'Hello',
        'message': 'This is a test message'
    })
    assert response.status_code == 200
    assert response.get_json()['success'] is True


def test_contact_missing_fields(client):
    """TEST 16: Missing contact fields returns error."""
    response = client.post('/api/contact', json={'name': 'Only Name'})
    assert response.status_code == 400
    assert response.get_json()['success'] is False


def test_contact_creates_user(client):
    """TEST 17: Contact form creates/gets user."""
    client.post('/api/contact', json={
        'name': 'Contact User',
        'email': 'contactuser@test.com',
        'subject': 'Test',
        'message': 'Msg'
    })
    with app.app_context():
        user = User.query.filter_by(email='contactuser@test.com').first()
        assert user is not None
        assert user.name == 'Contact User'


# ═══════════════════════════════════════════════════════════════
# TEST 18–20: ANALYTICS
# ═══════════════════════════════════════════════════════════════

def test_analytics_track(client):
    """TEST 18: Analytics tracking endpoint works."""
    response = client.post('/api/analytics/track', json={
        'page': '/test',
        'time_on_page': 120
    })
    assert response.status_code == 200
    assert response.get_json()['success'] is True
    with app.app_context():
        views = PageView.query.filter_by(page='/test').all()
        assert len(views) == 1
        assert views[0].time_on_page == 120


def test_analytics_track_no_data(client):
    """TEST 19: Analytics works with minimal data."""
    response = client.post('/api/analytics/track', json={})
    assert response.status_code == 200
    assert response.get_json()['success'] is True


def test_page_view_has_session_id(client):
    """TEST 20: Page views track session ID."""
    with client.session_transaction() as sess:
        sess['session_id'] = 'session-abc-123'
    client.get('/')
    with app.app_context():
        view = PageView.query.first()
        assert view.session_id == 'session-abc-123'


# ═══════════════════════════════════════════════════════════════
# TEST 21–23: ADMIN / AUTH
# ═══════════════════════════════════════════════════════════════

def test_admin_dashboard_unauthorized(client):
    """TEST 21: Admin dashboard redirects to login when not authenticated."""
    response = client.get('/admin/dashboard')
    assert response.status_code == 302
    assert '/admin/login' in response.location


def test_stripe_config(client):
    """TEST 22: Stripe config endpoint returns key."""
    response = client.get('/api/stripe/config')
    assert response.status_code == 200
    data = response.get_json()
    assert 'publishableKey' in data


def test_models_repr(client):
    """TEST 23: Database models are queryable and functional."""
    with app.app_context():
        user = User(email='model@test.com', name='Model Test')
        db.session.add(user)
        db.session.commit()

        booking = Booking(user_id=user.id, name='Model Booking',
                          email='model@test.com', tier='course')
        db.session.add(booking)
        db.session.commit()

        assert User.query.count() == 1
        assert Booking.query.count() == 1
        assert booking.user == user
        assert len(user.bookings) == 1
