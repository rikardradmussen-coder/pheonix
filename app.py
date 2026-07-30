"""
Project Phoenix — Flask Backend
Auth, Booking, Email, Analytics, Stripe Payments
"""

import os
import json
import uuid
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'phoenix-dev-key-change-in-prod')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///phoenix.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Mail config
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', '')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', '')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', 'rikardradmussen@gmail.com')

# Stripe config
STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY', '')
STRIPE_PUBLISHABLE_KEY = os.environ.get('STRIPE_PUBLISHABLE_KEY', '')

# Admin credentials
ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'rikardradmussen@gmail.com')
ADMIN_PASSWORD_HASH = os.environ.get('ADMIN_PASSWORD_HASH', generate_password_hash('phoenix2026'))

db = SQLAlchemy(app)
mail = Mail(app)
login_manager = LoginManager(app)
login_manager.login_view = 'admin_login'


# ═══════════════════════════════════════════════════════════════
# MODELS
# ═══════════════════════════════════════════════════════════════

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100))
    phone = db.Column(db.String(30))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    source = db.Column(db.String(50), default='website')
    tags = db.Column(db.String(200))
    is_subscribed = db.Column(db.Boolean, default=True)
    last_activity = db.Column(db.DateTime, default=datetime.utcnow)

    bookings = db.relationship('Booking', backref='user', lazy=True)
    page_views = db.relationship('PageView', backref='user', lazy=True)


class Booking(db.Model):
    __tablename__ = 'bookings'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30))
    tier = db.Column(db.String(50), nullable=False)
    message = db.Column(db.Text)
    preferred_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)


class PageView(db.Model):
    __tablename__ = 'page_views'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    session_id = db.Column(db.String(100))
    page = db.Column(db.String(200))
    referrer = db.Column(db.String(500))
    user_agent = db.Column(db.String(500))
    ip_address = db.Column(db.String(45))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    time_on_page = db.Column(db.Integer, default=0)


class AdminUser(UserMixin):
    def __init__(self, email):
        self.id = email
        self.email = email


# ═══════════════════════════════════════════════════════════════
# LOGIN MANAGER
# ═══════════════════════════════════════════════════════════════

@login_manager.user_loader
def load_user(user_id):
    if user_id == ADMIN_EMAIL:
        return AdminUser(user_id)
    return User.query.get(int(user_id)) if user_id.isdigit() else None


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.id != ADMIN_EMAIL:
            # For API routes return 401, for HTML routes redirect to login
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({'error': 'Unauthorized'}), 401
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function


# ═══════════════════════════════════════════════════════════════
# EMAIL HELPERS
# ═══════════════════════════════════════════════════════════════

def send_email(subject, recipient, body_html, body_text=None):
    """Send email via Flask-Mail."""
    if not app.config['MAIL_USERNAME']:
        app.logger.warning("Mail not configured — email skipped")
        return False
    try:
        msg = Message(
            subject=subject,
            recipients=[recipient] if isinstance(recipient, str) else recipient,
            html=body_html,
            body=body_text or body_html
        )
        mail.send(msg)
        return True
    except Exception as e:
        app.logger.error(f"Email send failed: {e}")
        return False


def send_welcome_email(user_email, user_name):
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;">
      <h2 style="color:#ff6b35;">Welcome to Project Phoenix, {user_name or 'Brother'}.</h2>
      <p>You just took the first real step. Most men never do.</p>
      <p>Your <strong>Phoenix Checklist</strong> is attached. Print it. Put it on your fridge. 
         Do Day 1 today — not tomorrow.</p>
      <p style="margin-top:30px;">Tomorrow I'll send you the story nobody tells: 
         the day I hit rock bottom.</p>
      <p style="color:#888;font-size:0.9rem;">— Rikard<br>Phuket, Thailand</p>
    </div>
    """
    return send_email("Your Phoenix Checklist is inside", user_email, html)


def send_booking_confirmation(booking):
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;">
      <h2 style="color:#ff6b35;">Discovery Call Confirmed</h2>
      <p>Hey {booking.name},</p>
      <p>Your Phoenix Discovery Call is booked for the <strong>{booking.tier}</strong> tier.</p>
      <p>I'll reach out within 24 hours to confirm the exact time.</p>
      <p>Until then — read the Phoenix Checklist. Start Day 1.</p>
      <p style="color:#888;font-size:0.9rem;">— Rikard</p>
    </div>
    """
    return send_email("Phoenix Discovery Call — Confirmed", booking.email, html)


def send_admin_notification(subject, body):
    return send_email(subject, ADMIN_EMAIL, body)


# ═══════════════════════════════════════════════════════════════
# ANALYTICS HELPERS
# ═══════════════════════════════════════════════════════════════

def get_session_id():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    return session['session_id']


def get_or_create_user(email):
    user = User.query.filter_by(email=email.lower()).first()
    if not user:
        user = User(email=email.lower())
        db.session.add(user)
        db.session.commit()
    return user


# ═══════════════════════════════════════════════════════════════
# ROUTES — PUBLIC
# ═══════════════════════════════════════════════════════════════

@app.route('/')
def index():
    """Sales page."""
    session_id = get_session_id()
    pv = PageView(
        session_id=session_id,
        page=request.path,
        referrer=request.referrer,
        user_agent=request.user_agent.string[:500] if request.user_agent else None,
        ip_address=request.headers.get('X-Forwarded-For', request.remote_addr)
    )
    db.session.add(pv)
    db.session.commit()
    return render_template('index.html', stripe_key=STRIPE_PUBLISHABLE_KEY)


@app.route('/api/subscribe', methods=['POST'])
def api_subscribe():
    """Lead magnet email capture."""
    data = request.get_json() or {}
    email = (data.get('email') or '').strip().lower()
    name = (data.get('name') or '').strip()
    source = (data.get('source') or 'website').strip()

    if not email:
        return jsonify({'success': False, 'error': 'Email required'}), 400

    user = User.query.filter_by(email=email).first()
    if user:
        user.last_activity = datetime.utcnow()
        user.name = name or user.name
        db.session.commit()
        return jsonify({'success': True, 'message': 'Already subscribed — welcome back'})

    user = User(email=email, name=name, source=source)
    db.session.add(user)
    db.session.commit()

    # Link page views to user
    session_id = get_session_id()
    PageView.query.filter_by(session_id=session_id, user_id=None).update({'user_id': user.id})
    db.session.commit()

    send_welcome_email(email, name)
    send_admin_notification(
        "New Phoenix Lead",
        f"<p>New subscriber: <strong>{name or 'Unknown'}</strong> ({email})<br>Source: {source}</p>"
    )

    return jsonify({'success': True, 'message': 'Welcome to Project Phoenix'})


@app.route('/api/book', methods=['POST'])
def api_book():
    """Discovery call booking."""
    data = request.get_json() or {}
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip().lower()
    phone = (data.get('phone') or '').strip()
    tier = (data.get('tier') or '').strip()
    message = (data.get('message') or '').strip()
    preferred_date_str = data.get('preferred_date', '').strip()

    if not name or not email or not tier:
        return jsonify({'success': False, 'error': 'Name, email, and tier are required'}), 400

    preferred_date = None
    if preferred_date_str:
        try:
            preferred_date = datetime.fromisoformat(preferred_date_str.replace('Z', '+00:00'))
        except ValueError:
            pass

    user = get_or_create_user(email)
    user.name = name
    user.phone = phone
    user.last_activity = datetime.utcnow()
    db.session.commit()

    booking = Booking(
        user_id=user.id,
        name=name,
        email=email,
        phone=phone,
        tier=tier,
        message=message,
        preferred_date=preferred_date,
        status='pending'
    )
    db.session.add(booking)
    db.session.commit()

    send_booking_confirmation(booking)
    send_admin_notification(
        f"New Booking: {tier}",
        f"""<p><strong>{name}</strong> booked a {tier} call.</p>
        <p>Email: {email}<br>Phone: {phone or 'N/A'}<br>Message: {message or 'N/A'}</p>"""
    )

    return jsonify({'success': True, 'booking_id': booking.id})


@app.route('/api/contact', methods=['POST'])
def api_contact():
    """General contact form."""
    data = request.get_json() or {}
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip().lower()
    subject = (data.get('subject') or 'Contact Form').strip()
    message = (data.get('message') or '').strip()

    if not name or not email or not message:
        return jsonify({'success': False, 'error': 'All fields required'}), 400

    user = get_or_create_user(email)
    user.name = name
    user.last_activity = datetime.utcnow()
    db.session.commit()

    send_admin_notification(
        f"Contact: {subject}",
        f"<p><strong>{name}</strong> ({email})</p><p>{message}</p>"
    )

    return jsonify({'success': True})


@app.route('/api/analytics/track', methods=['POST'])
def api_track():
    """Track page events (scroll depth, CTA clicks, etc.)."""
    data = request.get_json() or {}
    session_id = get_session_id()

    pv = PageView(
        session_id=session_id,
        page=data.get('page', 'unknown'),
        referrer=data.get('referrer'),
        user_agent=request.user_agent.string[:500] if request.user_agent else None,
        ip_address=request.headers.get('X-Forwarded-For', request.remote_addr),
        time_on_page=data.get('time_on_page', 0)
    )
    db.session.add(pv)
    db.session.commit()
    return jsonify({'success': True})


# ═══════════════════════════════════════════════════════════════
# ROUTES — STRIPE
# ═══════════════════════════════════════════════════════════════

@app.route('/api/stripe/config')
def stripe_config():
    return jsonify({'publishableKey': STRIPE_PUBLISHABLE_KEY})


@app.route('/api/stripe/create-checkout', methods=['POST'])
def create_checkout():
    """Create Stripe checkout session."""
    if not STRIPE_SECRET_KEY:
        return jsonify({'success': False, 'error': 'Stripe not configured'}), 503

    import stripe as stripe_lib
    stripe_lib.api_key = STRIPE_SECRET_KEY

    data = request.get_json() or {}
    tier = data.get('tier', 'course')
    email = (data.get('email') or '').strip().lower()

    price_map = {
        'course': 'price_course_19700',
        'group': 'price_group_49700',
        'coaching': 'price_coaching_250000',
        'retreat': 'price_retreat_750000'
    }

    price_id = price_map.get(tier, price_map['course'])

    try:
        checkout_session = stripe_lib.checkout.Session.create(
            line_items=[{'price': price_id, 'quantity': 1}],
            mode='payment' if tier in ['course', 'retreat'] else 'subscription',
            success_url=request.host_url + 'success?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.host_url,
            customer_email=email or None,
            metadata={'tier': tier}
        )
        return jsonify({'success': True, 'sessionId': checkout_session.id})
    except Exception as e:
        app.logger.error(f"Stripe error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/success')
def success():
    return render_template('index.html', success=True)


# ═══════════════════════════════════════════════════════════════
# ROUTES — ADMIN
# ═══════════════════════════════════════════════════════════════

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = (request.form.get('email') or '').strip().lower()
        password = request.form.get('password', '')
        if email == ADMIN_EMAIL and check_password_hash(ADMIN_PASSWORD_HASH, password):
            login_user(AdminUser(email))
            return redirect(url_for('admin_dashboard'))
        return render_template('index.html', admin_error='Invalid credentials')
    return render_template('index.html')


@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    return redirect(url_for('index'))


@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin analytics dashboard."""
    total_leads = User.query.count()
    new_leads_7d = User.query.filter(User.created_at >= datetime.utcnow() - timedelta(days=7)).count()
    total_bookings = Booking.query.count()
    pending_bookings = Booking.query.filter_by(status='pending').count()
    total_views = PageView.query.count()

    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(10).all()
    recent_leads = User.query.order_by(User.created_at.desc()).limit(10).all()

    # Conversion funnel
    funnel = {
        'page_views': total_views,
        'subscribers': total_leads,
        'bookings': total_bookings,
        'conversion_rate': round((total_bookings / max(total_views, 1)) * 100, 2)
    }

    return jsonify({
        'summary': {
            'total_leads': total_leads,
            'new_leads_7d': new_leads_7d,
            'total_bookings': total_bookings,
            'pending_bookings': pending_bookings,
            'total_views': total_views
        },
        'funnel': funnel,
        'recent_bookings': [
            {'id': b.id, 'name': b.name, 'email': b.email, 'tier': b.tier,
             'status': b.status, 'created_at': b.created_at.isoformat()}
            for b in recent_bookings
        ],
        'recent_leads': [
            {'id': u.id, 'email': u.email, 'name': u.name, 'source': u.source,
             'created_at': u.created_at.isoformat()}
            for u in recent_leads
        ]
    })


@app.route('/admin/bookings')
@login_required
def admin_bookings():
    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    return jsonify({
        'bookings': [
            {'id': b.id, 'name': b.name, 'email': b.email, 'phone': b.phone,
             'tier': b.tier, 'message': b.message, 'status': b.status,
             'preferred_date': b.preferred_date.isoformat() if b.preferred_date else None,
             'created_at': b.created_at.isoformat(), 'notes': b.notes}
            for b in bookings
        ]
    })


@app.route('/admin/bookings/<int:booking_id>', methods=['PUT'])
@login_required
def update_booking(booking_id):
    data = request.get_json() or {}
    booking = Booking.query.get_or_404(booking_id)
    if 'status' in data:
        booking.status = data['status']
    if 'notes' in data:
        booking.notes = data['notes']
    db.session.commit()
    return jsonify({'success': True})


@app.route('/admin/leads')
@login_required
def admin_leads():
    leads = User.query.order_by(User.created_at.desc()).all()
    return jsonify({
        'leads': [
            {'id': u.id, 'email': u.email, 'name': u.name, 'phone': u.phone,
             'source': u.source, 'tags': u.tags, 'is_subscribed': u.is_subscribed,
             'created_at': u.created_at.isoformat(), 'last_activity': u.last_activity.isoformat()}
            for u in leads
        ]
    })


@app.route('/admin/analytics')
@login_required
def admin_analytics():
    """Detailed analytics."""
    days = int(request.args.get('days', 30))
    since = datetime.utcnow() - timedelta(days=days)

    views_by_day = db.session.query(
        db.func.date(PageView.timestamp),
        db.func.count(PageView.id)
    ).filter(PageView.timestamp >= since).group_by(db.func.date(PageView.timestamp)).all()

    leads_by_source = db.session.query(
        User.source,
        db.func.count(User.id)
    ).filter(User.created_at >= since).group_by(User.source).all()

    bookings_by_tier = db.session.query(
        Booking.tier,
        db.func.count(Booking.id)
    ).filter(Booking.created_at >= since).group_by(Booking.tier).all()

    return jsonify({
        'period_days': days,
        'views_by_day': [{'date': str(d), 'count': c} for d, c in views_by_day],
        'leads_by_source': [{'source': s, 'count': c} for s, c in leads_by_source],
        'bookings_by_tier': [{'tier': t, 'count': c} for t, c in bookings_by_tier]
    })


# ═══════════════════════════════════════════════════════════════
# HEALTH CHECK
# ═══════════════════════════════════════════════════════════════

@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'timestamp': datetime.utcnow().isoformat()})


# ═══════════════════════════════════════════════════════════════
# INIT
# ═══════════════════════════════════════════════════════════════

with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
