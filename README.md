# 1. Initialize git (if not already done)
git init

# 2. Add your GitHub repository as the destination
git remote add origin https://github.com

# 3. Stage all your new automation files
git add .

# 4. Commit the changes
git commit -m "feat: add automated Google Play deployment pipeline"

# 5. Push the code live to GitHub
git branch -M main
git push -u origin main
# 🔥 Project Phoenix

**The Phoenix Rebirth System** — A complete Flask web application for Rikard Radmussen's coaching business targeting divorced men over 50.

---

## Features

| Feature | Description |
|---------|-------------|
| **Sales Page** | Conversion-optimized landing page with gold/black theme |
| **Lead Capture** | Email opt-in with welcome email automation |
| **Booking System** | Discovery call booking with tier selection |
| **Contact Form** | General inquiry form |
| **Admin Dashboard** | Analytics, leads, bookings management |
| **Stripe Integration** | Checkout sessions for paid tiers |
| **Email Automation** | Welcome emails, booking confirmations, admin alerts |
| **Analytics** | Page views, scroll depth, CTA tracking |
| **Responsive** | Mobile-first design |

---

## Quick Start

### Local Development

```bash
# 1. Clone / unzip the project
cd project_phoenix

# 2. Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py

# 5. Open http://127.0.0.1:5000
```

### Run Tests

```bash
pytest tests/test_app.py -v
```

**23 tests — all passing.**

---

## Project Structure

```
project_phoenix/
├── app.py                 # Flask backend (auth, booking, email, analytics)
├── templates/
│   └── index.html         # Sales page (gold/black theme)
├── static/
│   ├── css/style.css      # Complete theme stylesheet
│   ├── js/app.js          # SPA logic, forms, tracking
│   └── img/               # Image assets
├── tests/
│   └── test_app.py        # 23 passing tests
├── Dockerfile             # Production container
├── render.yaml            # Render.com deploy config
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

---

## Environment Variables

Create a `.env` file:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///phoenix.db
ADMIN_EMAIL=rikardradmussen@gmail.com
ADMIN_PASSWORD_HASH=pbkdf2:sha256:...  # generate with Werkzeug

# Email (Gmail SMTP)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Stripe
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
```

---

## Deployment

### Render.com (Recommended)

1. Push to GitHub
2. Connect repo to Render
3. Use `render.yaml` for blueprint deploy
4. Set environment variables in Render dashboard

### Docker

```bash
docker build -t project-phoenix .
docker run -p 5000:5000 --env-file .env project-phoenix
```

---

## Admin Access

- **URL:** `/admin/dashboard`
- **Login:** `/admin/login`
- **Default credentials:** Set via `ADMIN_EMAIL` and `ADMIN_PASSWORD_HASH`

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Sales page |
| `/health` | GET | Health check |
| `/api/subscribe` | POST | Lead magnet email capture |
| `/api/book` | POST | Discovery call booking |
| `/api/contact` | POST | Contact form |
| `/api/analytics/track` | POST | Event tracking |
| `/api/stripe/config` | GET | Stripe publishable key |
| `/api/stripe/create-checkout` | POST | Create checkout session |
| `/admin/dashboard` | GET | Admin analytics (auth required) |
| `/admin/bookings` | GET | All bookings (auth required) |
| `/admin/leads` | GET | All leads (auth required) |
| `/admin/analytics` | GET | Detailed analytics (auth required) |

---

## License

Private — For Rikard Radmussen's use only.

---

**Built with discipline. For men ready to rebuild.**
