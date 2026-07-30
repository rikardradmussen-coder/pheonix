# 🚀 PROJECT PHOENIX — DEPLOYMENT GUIDE

## OPTION A: Render.com (Recommended — 5 Minutes)

### Step 1: Push to GitHub (DONE ✓)
Your code is already on GitHub.

### Step 2: Create Render Account
1. Go to [render.com](https://render.com)
2. Sign up with GitHub
3. Verify email

### Step 3: Deploy via Blueprint
1. In Render dashboard, click **New +** → **Blueprint**
2. Connect your GitHub account
3. Select your `project-phoenix` repo
4. Render reads `render.yaml` and auto-configures:
   - Web Service (Python/Flask)
   - PostgreSQL database
   - Environment variables
5. Click **Apply**

### Step 4: Add Secret Environment Variables
Go to your Web Service → **Environment** → Add these:

```
ADMIN_PASSWORD_HASH=scrypt:32768:8:1$rFdktILW20opvyKN$5e012e08115674d7317178e0ad6f0c1a8568b94a34f8733c773eba82ef39877678b25c7f0eda46d6f522bdfc75cd282547c4776f88104d1ddaf05a1418a3151b
SECRET_KEY=d11e877dc1708a7c3289d3164b223980d43a04cf2e2c6e5e8158284849f9d858
MAIL_USERNAME=rikardradmussen@gmail.com
MAIL_PASSWORD=your-gmail-app-password
STRIPE_SECRET_KEY=sk_test_your_key
STRIPE_PUBLISHABLE_KEY=pk_test_your_key
```

### Step 5: Deploy
Click **Manual Deploy** → **Deploy latest commit**

Wait 2-3 minutes. Your site is live at:
`https://project-phoenix.onrender.com`

---

## OPTION B: Manual Deploy (More Control)

### Step 1: Create Web Service Manually
1. Render dashboard → **New +** → **Web Service**
2. Select your GitHub repo
3. Configure:
   - **Name:** project-phoenix
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn --bind 0.0.0.0:$PORT --workers 2 app:app`
   - **Plan:** Starter ($7/month)

### Step 2: Create Database
1. **New +** → **PostgreSQL**
2. Name: `phoenix-db`
3. Plan: Starter (free)
4. Copy the **Internal Database URL**

### Step 3: Add Environment Variables
Same as Option A, plus:
```
DATABASE_URL=postgres://phoenix:... (from Step 2)
```

### Step 4: Deploy
Click **Create Web Service**

---

## 🔧 POST-DEPLOY VERIFICATION

After deploy, test these URLs:

| URL | Expected Result |
|-----|----------------|
| `https://your-app.onrender.com` | Sales page loads with your photos |
| `https://your-app.onrender.com/health` | `{"status": "ok"}` |
| `https://your-app.onrender.com/api/stripe/config` | `{"publishableKey": "..."}` |

Test the forms:
1. Subscribe with test email → Check database
2. Book a discovery call → Check admin notifications
3. Submit contact form → Verify email flow

---

## 🌐 CUSTOM DOMAIN (Optional)

1. Buy domain: Namecheap / Cloudflare / GoDaddy
   - Suggestion: `projectphoenix.life` or `rikardradmussen.com`
2. In Render → Your Service → **Settings** → **Custom Domain**
3. Add domain → Copy DNS records
4. In your domain registrar → Add CNAME record pointing to Render
5. Wait 5-30 minutes for propagation

---

## 📧 EMAIL SETUP (Gmail)

1. Enable 2-Factor Authentication on Gmail
2. Go to Google Account → Security → App Passwords
3. Generate app password for "Mail"
4. Copy 16-char password to `MAIL_PASSWORD` env var
5. Test: Subscribe on your live site → Check if welcome email arrives

---

## 💳 STRIPE SETUP

1. Create Stripe account: [stripe.com](https://stripe.com)
2. Developers → API Keys → Copy keys
3. Add to environment variables
4. Create products in Stripe Dashboard:
   - Course: $197 (one-time)
   - Group: $497/month (subscription)
   - Coaching: $2,500/month (subscription)
   - Retreat: $7,500 (one-time)
5. Copy price IDs into `app.py` (search for `price_map`)

---

## 🔄 AUTO-DEPLOY

Every `git push` to `main` branch automatically redeploys.

To disable: Render → Your Service → **Settings** → Toggle **Auto-Deploy**

---

## 🆘 TROUBLESHOOTING

| Problem | Solution |
|---------|----------|
| Build fails | Check `requirements.txt` is in repo root |
| Database error | Verify `DATABASE_URL` env var |
| Photos not loading | Check `static/img/` folder is committed |
| Emails not sending | Verify Gmail app password (not regular password) |
| Admin login fails | Double-check `ADMIN_PASSWORD_HASH` |

---

**Deploy now. The world needs to see this.**
