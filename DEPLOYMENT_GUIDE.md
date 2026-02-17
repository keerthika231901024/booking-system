# 🚀 Deployment Guide - Render Cloud Platform

## 📋 Pre-Deployment Checklist

✅ **Files Ready for Deployment:**
- [x] `app.py` - Flask application (production-ready)
- [x] `requirements.txt` - Python dependencies with gunicorn
- [x] `Procfile` - Web server configuration
- [x] `runtime.txt` - Python version specification
- [x] `.gitignore` - Git ignore patterns
- [x] `.env.example` - Environment variable template
- [x] All backend modules (auth_manager.py, order_manager.py, etc.)
- [x] Templates and static files

✅ **Production Configurations:**
- [x] Host set to `0.0.0.0` (accepts connections from anywhere)
- [x] Port reads from `PORT` environment variable
- [x] Secret key uses environment variable
- [x] Gunicorn configured as WSGI server
- [x] Debug mode disabled in production
- [x] Logging configured for production
- [x] Database initialization automatic

---

## 🌐 Deployment on Render (Recommended)

### Why Render?
- ✅ Free tier available
- ✅ Automatic deployments from Git
- ✅ Built-in SSL certificates
- ✅ Easy environment variable management
- ✅ Automatic scaling
- ✅ PostgreSQL database available

### Step-by-Step Deployment

#### 1. Prepare Git Repository

```bash
# Initialize Git (if not already done)
cd c:\Users\jayas\OneDrive\Desktop\placementsample
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - Production-ready Flask app"

# Create GitHub repository (go to github.com)
# Then connect local repo to GitHub
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

#### 2. Sign Up for Render

1. Go to: https://render.com/
2. Click **"Get Started for Free"**
3. Sign up with GitHub (recommended for easy deployment)
4. Authorize Render to access your repositories

#### 3. Create New Web Service

1. Click **"New +"** button in dashboard
2. Select **"Web Service"**
3. Connect your GitHub repository
4. Configure the service:

**Basic Settings:**
```
Name: booking-management-system
Region: Oregon (or closest to you)
Branch: main
Root Directory: (leave empty)
Runtime: Python 3
```

**Build Settings:**
```
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app --log-file -
```

**Instance Type:**
```
Free (512 MB RAM, shared CPU)
```

#### 4. Environment Variables

Click **"Advanced"** and add environment variables:

```
SECRET_KEY = your-random-secret-key-here-generate-strong-one
FLASK_ENV = production
```

**Generate Strong Secret Key:**
```python
# Run this in Python to generate a secure key:
import secrets
print(secrets.token_hex(32))
```

#### 5. Deploy

1. Click **"Create Web Service"**
2. Render will:
   - Clone your repository
   - Install dependencies from requirements.txt
   - Run gunicorn with your Flask app
   - Assign a public URL (e.g., https://booking-management-system.onrender.com)
3. Wait 2-5 minutes for deployment
4. Check logs for any errors

#### 6. Access Your Application

Your app will be available at:
```
https://YOUR-APP-NAME.onrender.com
```

Example:
```
https://booking-management-system.onrender.com
```

---

## 🔧 Alternative Deployment: Heroku

### Heroku Setup

1. Install Heroku CLI: https://devcenter.heroku.com/articles/heroku-cli

2. Login and create app:
```bash
heroku login
heroku create booking-management-system
```

3. Deploy:
```bash
git push heroku main
```

4. Set environment variables:
```bash
heroku config:set SECRET_KEY=your-secret-key
heroku config:set FLASK_ENV=production
```

5. Open app:
```bash
heroku open
```

---

## 🔧 Alternative Deployment: Railway

### Railway Setup

1. Go to: https://railway.app/
2. Sign up with GitHub
3. Click **"New Project"**
4. Select **"Deploy from GitHub repo"**
5. Choose your repository
6. Railway auto-detects Python and uses Procfile
7. Add environment variables in Settings
8. Deploy automatically

---

## 🗄️ Database Considerations

### Current Setup (SQLite)

✅ **Works for demo/testing**
- File-based database (bookings.db)
- Automatically created on first run
- Suitable for free tier deployments
- Data persists in Render's persistent disk

⚠️ **Limitations:**
- Not suitable for high traffic
- Limited concurrent writes
- File-based (can be lost on redeployment)

### Production Database (PostgreSQL)

For production, upgrade to PostgreSQL:

#### On Render:

1. Create PostgreSQL database:
   - Dashboard → **"New +"** → **"PostgreSQL"**
   - Free tier: 90 days, then $7/month

2. Get connection details:
   - Copy **"Internal Database URL"**

3. Update environment variables:
   - Add `DATABASE_URL=postgresql://...`

4. Modify `database_manager.py`:
```python
import os
import psycopg2
from psycopg2.extras import RealDictCursor

DATABASE_URL = os.environ.get('DATABASE_URL')

if DATABASE_URL:
    # PostgreSQL
    conn = psycopg2.connect(DATABASE_URL)
else:
    # SQLite (fallback)
    conn = sqlite3.connect('bookings.db')
```

5. Update requirements.txt:
```
psycopg2-binary==2.9.9
```

---

## 🐛 Common Deployment Issues & Fixes

### Issue 1: Application Not Starting

**Error:** `Web service failed to start`

**Solutions:**
```bash
# Check logs in Render dashboard
# Common causes:
1. Missing dependencies in requirements.txt
2. Syntax errors in app.py
3. Import errors

# Fix: Test locally first
gunicorn app:app
```

### Issue 2: Static Files Not Loading

**Error:** CSS/JS not found (404)

**Solutions:**
```python
# Ensure proper static file configuration
app = Flask(__name__, static_folder='static', static_url_path='/static')
```

### Issue 3: Database Not Found

**Error:** `OperationalError: unable to open database file`

**Solutions:**
1. Ensure database initialization in code
2. Check Render has persistent disk enabled
3. Verify file paths are relative, not absolute

### Issue 4: Port Binding Failed

**Error:** `Address already in use`

**Solution:**
```python
# Ensure PORT comes from environment
port = int(os.environ.get('PORT', 5000))
app.run(host='0.0.0.0', port=port)
```

### Issue 5: Secret Key Not Set

**Error:** `RuntimeError: The session is unavailable`

**Solution:**
```bash
# Add SECRET_KEY to Render environment variables
SECRET_KEY=your-generated-secret-key
```

### Issue 6: Module Not Found

**Error:** `ModuleNotFoundError: No module named 'gunicorn'`

**Solution:**
```
# Ensure requirements.txt includes all dependencies
pip freeze > requirements.txt
```

### Issue 7: Database Resets on Deploy

**Cause:** SQLite file lost during redeployment

**Solutions:**
1. Use Render persistent disk
2. Migrate to PostgreSQL for production
3. Enable backup/restore

---

## 🧪 Testing Deployment Locally

Before deploying, test production setup locally:

### 1. Install Gunicorn

```bash
pip install gunicorn
```

### 2. Run with Gunicorn

```bash
# Test production server
gunicorn app:app --bind 0.0.0.0:5000 --log-level info

# Access at: http://localhost:5000
```

### 3. Test Environment Variables

```bash
# Windows PowerShell
$env:FLASK_ENV="production"
$env:SECRET_KEY="test-secret-key"
$env:PORT="8000"
gunicorn app:app --bind 0.0.0.0:8000
```

### 4. Check for Errors

```bash
# Monitor logs
gunicorn app:app --log-level debug
```

---

## 📊 Performance Optimization

### Gunicorn Configuration

Create `gunicorn.conf.py`:

```python
# Number of worker processes
workers = 2

# Worker class
worker_class = 'sync'

# Bind address
bind = '0.0.0.0:8000'

# Logging
accesslog = '-'
errorlog = '-'
loglevel = 'info'

# Timeouts
timeout = 120
keepalive = 5

# Max requests per worker (prevents memory leaks)
max_requests = 1000
max_requests_jitter = 50
```

Update Procfile:
```
web: gunicorn app:app -c gunicorn.conf.py
```

### CDN for Static Files

For better performance:
1. Host static files on CDN (Cloudflare, AWS CloudFront)
2. Update template references
3. Enable caching headers

---

## 🔒 Security Best Practices

### 1. Environment Variables

**Never commit:**
- `.env` file
- Database credentials
- API keys
- Secret keys

**Always use:**
- Environment variables
- Secrets management
- `.env.example` template

### 2. HTTPS/SSL

✅ **Render provides free SSL automatically**
- All traffic encrypted
- Certificate auto-renewal
- HTTPS redirect enabled

### 3. Secret Key

```python
# Generate strong secret key
import secrets
SECRET_KEY = secrets.token_hex(32)
```

### 4. CSRF Protection

For production, add Flask-WTF:
```bash
pip install Flask-WTF
```

### 5. Rate Limiting

Install Flask-Limiter:
```bash
pip install Flask-Limiter
```

---

## 📈 Monitoring & Logs

### Render Dashboard

1. **Metrics:**
   - CPU usage
   - Memory usage
   - Request count
   - Response times

2. **Logs:**
   - Real-time log streaming
   - Download log history
   - Filter by severity

3. **Alerts:**
   - Email notifications
   - Slack integration
   - Discord webhooks

### Application Logs

Your app already has logging:
```python
from logger_config import logger_manager
logger = logger_manager.get_logger()

# Logs written to logs/ directory
# Render streams these to dashboard
```

---

## 💰 Cost Estimation

### Free Tier (Render)

**Included:**
- 750 hours/month web service
- 512 MB RAM
- Shared CPU
- Free SSL
- Automatic deployments

**Limitations:**
- Spins down after 15 min inactivity
- First request slow (cold start)
- 100 GB bandwidth/month

### Paid Tier ($7/month)

**Benefits:**
- Always on (no cold starts)
- Faster CPU
- 512 MB+ RAM
- Priority support
- Custom domains

---

## 🎯 Post-Deployment Checklist

After deployment:

- [ ] Test registration
- [ ] Test login/logout
- [ ] Test book purchases
- [ ] Test booking creation
- [ ] Test all navigation links
- [ ] Check responsive design (mobile)
- [ ] Verify HTTPS working
- [ ] Check logs for errors
- [ ] Test concurrent users
- [ ] Monitor performance
- [ ] Set up custom domain (optional)
- [ ] Enable backups
- [ ] Configure monitoring alerts

---

## 🔄 Continuous Deployment

Render auto-deploys on Git push:

```bash
# Make changes locally
git add .
git commit -m "Update feature"
git push origin main

# Render automatically:
# 1. Detects push
# 2. Builds new version
# 3. Deploys seamlessly
# 4. Zero downtime
```

---

## 📞 Support Resources

### Render Documentation
- https://render.com/docs
- https://render.com/docs/deploy-flask

### Flask Production Guide
- https://flask.palletsprojects.com/en/3.0.x/deploying/

### Gunicorn Documentation
- https://docs.gunicorn.org/en/stable/

---

## 🎉 Your App is Production-Ready!

**Deployment URL Example:**
```
https://booking-management-system.onrender.com
```

**Features:**
✅ Automatic HTTPS
✅ Zero-downtime deployments
✅ Auto-scaling
✅ Free SSL certificate
✅ Custom domain support
✅ Environment variables
✅ Logging & monitoring
✅ Git-based deployments

**Perfect for:**
- Technical interviews
- Portfolio demonstrations
- Internship assessments
- Client presentations
- Production MVPs

---

**🚀 Ready to Deploy? Follow the steps above and your app will be live in minutes!**
