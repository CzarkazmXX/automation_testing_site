# Vercel Deployment Guide

Complete guide for deploying the E-Commerce Demo to Vercel's serverless platform.

## Table of Contents

- [Quick Deploy](#quick-deploy)
- [Architecture Overview](#architecture-overview)
- [Step-by-Step Deployment](#step-by-step-deployment)
- [Database Behavior](#database-behavior)
- [Testing the Deployment](#testing-the-deployment)
- [Configuration Files](#configuration-files)
- [Troubleshooting](#troubleshooting)
- [Custom Domain](#custom-domain-optional)
- [Performance Notes](#performance-notes)
- [Cost Information](#cost-information)

---

## Quick Deploy

### Prerequisites

- Node.js 14+ installed
- Vercel account (free at [vercel.com](https://vercel.com))
- Git repository (optional but recommended)

### One-Command Deploy

```bash
# Install Vercel CLI globally
npm install -g vercel

# Login to Vercel
vercel login

# Deploy to preview (test deployment)
vercel

# Deploy to production
vercel --prod
```

That's it! Your app will be live at a `*.vercel.app` URL.

---

## Architecture Overview

### How It Works on Vercel vs Locally

| Aspect | Local Development | Vercel Production |
|--------|------------------|-------------------|
| **Runtime** | Persistent Python process | Serverless functions (cold start) |
| **Database** | SQLite file persists | SQLite resets on every cold start |
| **Sessions** | File-based sessions | In-memory sessions (ephemeral) |
| **Startup** | Once per `python run.py` | Once per serverless function invocation |
| **Requests** | Handled by long-running Flask app | Each request may spawn new function |

### Serverless Function Behavior

**On Vercel:**
1. First request triggers a "cold start" (1-3 seconds)
2. Function initializes: Flask app + database creation + seeding
3. Function handles the request
4. Function stays "warm" for ~5-10 minutes
5. If no requests, function goes cold and process repeats

**What This Means:**
- Database resets whenever the function goes cold
- Fresh demo data on every cold start
- No state persists between cold starts
- Perfect for demos - always shows clean state!

### Database Handling

**SQLite Auto-Reset (PERFECT for Demos!):**
- SQLite database is created in `/tmp` directory
- `/tmp` is ephemeral on serverless functions
- Every cold start = fresh database with seed data
- Demo always shows pristine state
- All 14 bugs always present and testable

**Why This Is Good:**
- No need to reset demo between presentations
- Always shows correct inventory counts
- No accumulated test orders cluttering the system
- Every visitor sees a fresh, clean store

---

## Step-by-Step Deployment

### Step 1: Install Vercel CLI

```bash
# Install globally
npm install -g vercel

# Verify installation
vercel --version
```

Expected output: `Vercel CLI 33.0.0` (or similar)

### Step 2: Login to Vercel

```bash
vercel login
```

This will:
1. Open your browser
2. Prompt you to login/sign up
3. Authenticate your CLI
4. Return to terminal when complete

### Step 3: Deploy to Preview

```bash
# From your project root
cd C:\Users\jacos\ecommerce-demo

# Deploy preview (test deployment)
vercel
```

**What Happens:**
1. Vercel detects your project type (Python/Flask)
2. Reads `vercel.json` configuration
3. Builds your application
4. Deploys to a preview URL like: `ecommerce-demo-abc123.vercel.app`

**Interactive Prompts:**
```
? Set up and deploy "C:\Users\jacos\ecommerce-demo"? [Y/n] y
? Which scope do you want to deploy to? Your Name
? Link to existing project? [y/N] n
? What's your project's name? ecommerce-demo
? In which directory is your code located? ./
```

**Output:**
```
Deploying...
✓ Deployment ready [1m]
https://ecommerce-demo-abc123.vercel.app
```

### Step 4: Test Preview Deployment

Visit the preview URL and test:
- Browse products
- Add items to cart
- Test checkout flow
- Verify all 14 bugs are present

### Step 5: Deploy to Production

```bash
# Deploy to production URL
vercel --prod
```

This deploys to your production URL: `ecommerce-demo.vercel.app`

**Difference from Preview:**
- Production URL stays consistent
- Preview URLs change with each deployment
- Both work the same way technically

### Step 6: View Deployment

```bash
# Open in browser
vercel --prod --open

# View deployment details
vercel inspect
```

---

## Database Behavior

### SQLite on Vercel

**How It Works:**
```python
# In api/index.py
with app.app_context():
    db.create_all()  # Creates tables in /tmp/database.sqlite

    if Product.query.count() == 0:
        seed_database()  # Adds 20 products, 3 users
```

**Lifecycle:**
1. **Cold Start**: Function initializes, creates DB, seeds data
2. **Warm Requests**: Database persists in memory
3. **Function Goes Cold**: Database disappears
4. **Next Request**: Process repeats from step 1

### Why This Is Perfect for Demos

**Advantages:**
- Always fresh data
- No cleanup needed between demos
- Bugs always reproducible
- No accumulated test data
- Inventory counts always correct
- Shopping cart starts empty

**For Example:**
- Bug #9 (Inventory Race Condition) always testable with full stock
- Bug #6 (Session Cart Loss) demonstrates cleanly
- Bug #11 (Tax Calculation) shows on every order

### When You Need Persistent Data

If you need data to persist, use **Vercel Postgres** (free tier available):

```bash
# Add Postgres to your project
vercel env add DATABASE_URL

# Update app/__init__.py
# Replace: SQLALCHEMY_DATABASE_URI = 'sqlite:///ecommerce.db'
# With: SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
```

**For This Demo:** SQLite auto-reset is preferred! It keeps the demo clean.

---

## Testing the Deployment

### Manual Testing All 14 Bugs

**Your Vercel URL:** `https://ecommerce-demo.vercel.app` (replace with actual)

#### Bug #1: Search XSS Vulnerability
```
1. Go to: https://your-app.vercel.app
2. Enter in search: <script>alert('XSS')</script>
3. Submit search
4. Bug confirmed if alert appears
```

#### Bug #2: Price Display Inconsistency
```
1. Browse products on homepage
2. Note prices (e.g., "$49.99", "$29.9")
3. Click product for details
4. Bug confirmed if decimal places inconsistent
```

#### Bug #3: Race Condition - Duplicate Cart Items
```
1. Find a product
2. Rapidly click "Add to Cart" 5+ times
3. View cart
4. Bug confirmed if quantity > number of clicks
```

#### Bug #4: Negative Quantity Bug
```
1. Add item to cart
2. In cart, enter negative quantity (e.g., "-5")
3. Click update
4. Bug confirmed if negative quantity accepted
```

#### Bug #5: Cart Total Calculation Error
```
1. Add multiple items to cart
2. Calculate expected total manually
3. Compare with displayed total
4. Bug confirmed if totals don't match
```

#### Bug #6: Session Cart Loss
```
1. Add items to cart
2. Wait 100+ seconds of inactivity
3. Interact with site
4. Bug confirmed if cart empties
```

#### Bug #7: Email Validation Missing
```
1. Add items to cart
2. Go to checkout
3. Enter invalid email: "notanemail"
4. Submit form
5. Bug confirmed if accepted
```

#### Bug #8: Double Submit Creates Duplicates
```
1. Fill checkout form
2. Rapidly click "Place Order" multiple times
3. Bug confirmed if multiple orders created
```

#### Bug #9: Inventory Race Condition
```
Requires multiple browser tabs:
1. Find product with limited stock
2. Open 5+ tabs
3. In each tab, add max quantity to cart
4. Checkout from all tabs simultaneously
5. Bug confirmed if total sold > stock
```

#### Bug #10: Payment Failure Creates Order
```
(This requires code inspection - payment always "succeeds")
1. Review app/routes.py line ~250
2. Note order created before payment processed
3. Bug: If payment failed, order still exists
```

#### Bug #11: Tax Calculation Error
```
1. Add items totaling $100
2. Go to checkout
3. View tax amount
4. Bug confirmed if tax = $80 (80% vs 8%)
```

#### Bug #12: Order Number Collision
```
Requires concurrent requests:
1. Have 2+ people checkout simultaneously
2. Check order numbers
3. Bug confirmed if duplicate order numbers
```

#### Bug #13: Password Not Hashed
```
(Code inspection bug)
1. Review app/models.py
2. See password stored as plain text
3. Security vulnerability confirmed
```

#### Bug #14: SQL Injection Vulnerability
```
1. Go to login page
2. Enter username: admin' OR '1'='1
3. Enter any password
4. Bug confirmed if SQL query vulnerable
```

### Automated Testing

**Run Playwright tests against live site:**

```bash
# Update test base URL
export BASE_URL=https://your-app.vercel.app

# Run tests
cd tests
pytest --headed --base-url=$BASE_URL
```

**Note:** Some tests (race conditions, session timeout) may behave differently due to serverless architecture.

---

## Configuration Files

### vercel.json

**Location:** `C:\Users\jacos\ecommerce-demo\vercel.json`

```json
{
  "version": 2,
  "builds": [
    {
      "src": "api/index.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/static/(.*)",
      "dest": "/app/static/$1"
    },
    {
      "src": "/(.*)",
      "dest": "api/index.py"
    }
  ],
  "env": {
    "FLASK_ENV": "production"
  }
}
```

**Explanation:**
- `builds`: Tells Vercel to build Python function from `api/index.py`
- `routes`: URL routing configuration
  - Static files served from `/app/static/`
  - All other requests go to Flask app
- `env`: Environment variables (production mode)

**Advanced Options:**
```json
{
  "functions": {
    "api/index.py": {
      "memory": 1024,
      "maxDuration": 10
    }
  }
}
```

### api/index.py

**Location:** `C:\Users\jacos\ecommerce-demo\api\index.py`

**Purpose:** Serverless function entry point

```python
# Key sections:

# 1. Import Flask app
from app import create_app, db

# 2. Create app instance
app = create_app()

# 3. Initialize database on cold start
with app.app_context():
    db.create_all()
    if Product.query.count() == 0:
        seed_database()

# 4. Export handler for Vercel
def handler(request):
    return app(request)
```

**Why This Works:**
- Vercel calls `handler()` for each request
- First call triggers database initialization
- Subsequent warm calls use existing database
- Cold starts recreate everything

### .vercelignore

**Location:** `C:\Users\jacos\ecommerce-demo\.vercelignore`

**Purpose:** Exclude files from deployment

```
# Don't deploy test files (saves space)
tests/
pytest.ini

# Don't deploy local database
*.db
*.sqlite

# Don't deploy virtual environments
venv/
env/

# Don't deploy development scripts
run.py
```

**Why This Matters:**
- Smaller deployments are faster
- Reduces deployment size (under 10MB)
- Secrets stay local (.env files excluded)

### requirements.txt

**Critical for Vercel:**
```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
```

**Note:** Playwright/pytest excluded from production (testing only)

**Vercel reads this file** and installs dependencies automatically.

---

## Troubleshooting

### Common Issues and Solutions

#### Issue: "Build Failed - Module Not Found"

**Error:**
```
Error: Cannot find module 'app'
ModuleNotFoundError: No module named 'app'
```

**Solution:**
```bash
# Ensure api/index.py has correct path setup
sys.path.insert(0, str(Path(__file__).parent.parent))
```

**Check:**
- `api/index.py` exists
- `app/__init__.py` exists
- `vercel.json` points to correct file

#### Issue: "500 Internal Server Error"

**Symptoms:**
- Site loads but shows error page
- No products displayed

**Solution:**
```bash
# View logs
vercel logs

# Look for database errors
vercel logs --follow
```

**Common Causes:**
- Database initialization failed
- Import errors in Python code
- Missing environment variables

#### Issue: "Static Files Not Loading"

**Symptoms:**
- Page loads but no CSS/JS
- Bootstrap styling missing
- Images broken

**Solution:**

Check `vercel.json` routes:
```json
{
  "src": "/static/(.*)",
  "dest": "/app/static/$1"
}
```

**Verify:**
- Static files are in `app/static/` directory
- Route matches your template references
- File paths are lowercase (case-sensitive on Linux)

#### Issue: "Database Resets Too Frequently"

**Symptoms:**
- Cart empties unexpectedly
- Products disappear
- Session lost

**Understanding:**
- This is expected behavior on Vercel
- Functions go cold after 5-10 minutes of inactivity
- For demos, this is a feature, not a bug!

**Solutions:**
1. **Accept it** (recommended for demos)
2. **Keep warm** with cron job (Vercel Cron)
3. **Use persistent storage** (Vercel Postgres)

#### Issue: "Deployment Stuck on Building"

**Symptoms:**
- Build takes 5+ minutes
- No progress shown

**Solution:**
```bash
# Cancel and retry
Ctrl+C

# Clear cache and redeploy
vercel --force

# Check build output
vercel logs
```

#### Issue: "Custom Domain Not Working"

**Symptoms:**
- Domain added but site not loading
- DNS errors

**Solution:**
```bash
# Verify domain settings
vercel domains ls

# Check DNS records
# A record: 76.76.21.21
# CNAME: cname.vercel-dns.com
```

### Viewing Logs

```bash
# Real-time logs
vercel logs --follow

# Recent logs
vercel logs

# Logs for specific deployment
vercel logs [deployment-url]

# Filter by function
vercel logs --output=api/index.py
```

**What to Look For:**
- `Database initialization error` - DB creation failed
- `ModuleNotFoundError` - Import issues
- `500 Internal Server Error` - Application errors

### Rolling Back Deployments

```bash
# List all deployments
vercel ls

# Output:
# ecommerce-demo-abc123.vercel.app
# ecommerce-demo-def456.vercel.app

# Promote previous deployment to production
vercel promote ecommerce-demo-abc123.vercel.app
```

### Debug Mode

**Enable detailed logs in Flask:**

Add to `vercel.json`:
```json
{
  "env": {
    "FLASK_ENV": "production",
    "FLASK_DEBUG": "1"
  }
}
```

**Warning:** Don't use in real production (security risk)!

---

## Custom Domain (Optional)

### Adding Custom Domain

**Step 1: Add Domain to Vercel**

```bash
# Add domain via CLI
vercel domains add yourdomain.com

# Or via Dashboard
# 1. Go to project settings
# 2. Click "Domains"
# 3. Enter domain name
# 4. Click "Add"
```

**Step 2: Configure DNS**

**Option A: Nameservers (Recommended)**
```
ns1.vercel-dns.com
ns2.vercel-dns.com
```

**Option B: A Record**
```
Type: A
Name: @
Value: 76.76.21.21
```

**Option C: CNAME**
```
Type: CNAME
Name: www
Value: cname.vercel-dns.com
```

**Step 3: Verify Domain**

```bash
# Check domain status
vercel domains ls

# Should show "verified"
```

**Step 4: SSL Certificate**

Vercel automatically provisions SSL certificates:
- Uses Let's Encrypt
- Auto-renews
- HTTPS enforced
- No configuration needed

### Custom Domain Examples

**Root Domain:**
```
Domain: store.yourdomain.com
DNS: CNAME -> cname.vercel-dns.com
Result: https://store.yourdomain.com
```

**Subdomain:**
```
Domain: demo.ecommerce.io
DNS: A -> 76.76.21.21
Result: https://demo.ecommerce.io
```

### Redirects

**Redirect www to non-www:**

Add to `vercel.json`:
```json
{
  "redirects": [
    {
      "source": "www.yourdomain.com",
      "destination": "https://yourdomain.com",
      "permanent": true
    }
  ]
}
```

---

## Performance Notes

### Cold Start Times

**First Request (Cold Start):**
- Initial request: 1-3 seconds
- Includes: Function initialization + database creation + seed data
- Acceptable for demo purposes

**Subsequent Requests (Warm):**
- Response time: 50-200ms
- Much faster than cold starts
- Function stays warm 5-10 minutes

### Optimization Strategies

#### 1. Keep Functions Warm

**Vercel Cron (Pro plan):**
```json
{
  "crons": [
    {
      "path": "/",
      "schedule": "*/5 * * * *"
    }
  ]
}
```

Pings your site every 5 minutes to keep warm.

#### 2. Reduce Cold Start Time

**Minimize dependencies in `requirements.txt`:**
```
# Only include production dependencies
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3

# Exclude testing dependencies
# Playwright, pytest, etc.
```

#### 3. Enable Edge Caching

**Cache static assets:**
```json
{
  "headers": [
    {
      "source": "/static/(.*)",
      "headers": [
        {
          "key": "Cache-Control",
          "value": "public, max-age=31536000, immutable"
        }
      ]
    }
  ]
}
```

### Performance Monitoring

```bash
# View function performance
vercel inspect --logs

# Check cold start frequency
# Look for "Cold boot" in logs
vercel logs | grep "Cold"
```

### Caching Strategies

**Browser Caching:**
- Static files: 1 year cache
- HTML: No cache (always fresh)
- API responses: No cache

**CDN Caching:**
- Vercel's Edge Network caches static assets
- 70+ global locations
- Automatic optimization

### Expected Performance

| Metric | Value |
|--------|-------|
| Cold Start | 1-3 seconds |
| Warm Response | 50-200ms |
| TTFB | <100ms (warm) |
| Function Duration | <1 second |
| Monthly Bandwidth | Unlimited (free tier) |

---

## Cost Information

### Vercel Free Tier

**Included Forever Free:**
- Unlimited deployments
- Unlimited bandwidth
- Automatic HTTPS
- 100 GB bandwidth/month
- Serverless functions: 100 hours/month
- 100 deployments/day

**Perfect For:**
- Demos and prototypes
- Personal projects
- Portfolio sites
- Testing and staging

### Usage for This Demo

**Estimated Monthly Usage:**
- Function execution: ~5 hours
- Bandwidth: ~1-5 GB
- Deployments: 10-20

**Cost:** $0 (well within free tier)

### When You Might Need Pro

**Pro Plan ($20/month) includes:**
- Team collaboration
- Password protection
- Advanced analytics
- Commercial use
- Priority support
- Higher limits

**Upgrade If:**
- Using for client demos (commercial use)
- Need password protection
- Want detailed analytics
- Require team access

### Cost Comparison

| Service | Free Tier | Cost for This Demo |
|---------|-----------|-------------------|
| **Vercel** | Generous | $0/month |
| **Heroku** | Limited | $7/month (Eco dyno) |
| **AWS** | Complex | $5-10/month |
| **Railway** | $5 credit | $5/month |
| **DigitalOcean** | None | $12/month (droplet) |

**Winner for Demos: Vercel** - Best free tier, easiest setup, perfect for this use case.

### Monitoring Usage

**Via CLI:**
```bash
# View usage stats
vercel teams usage
```

**Via Dashboard:**
1. Go to vercel.com/dashboard
2. Click your project
3. View "Usage" tab

**What to Monitor:**
- Bandwidth (100 GB limit)
- Function hours (100 hours limit)
- Build time (6000 minutes limit)

**Alerts:**
- Vercel emails you at 80% usage
- Upgrade prompt at 100%
- No overage charges on free tier (functions stop)

---

## Quick Reference

### Essential Commands

```bash
# Install CLI
npm install -g vercel

# Login
vercel login

# Deploy preview
vercel

# Deploy production
vercel --prod

# View logs
vercel logs

# List deployments
vercel ls

# Remove deployment
vercel rm [deployment-id]

# Help
vercel --help
```

### Important URLs

- **Vercel Dashboard:** https://vercel.com/dashboard
- **Documentation:** https://vercel.com/docs
- **Status:** https://vercel.com/status
- **Support:** https://vercel.com/support

### Project URLs After Deployment

```
Production: https://ecommerce-demo.vercel.app
Preview: https://ecommerce-demo-abc123.vercel.app
Dashboard: https://vercel.com/your-username/ecommerce-demo
```

---

## Best Practices

### For Demo Purposes

1. **Keep SQLite Database** - Auto-reset is perfect for demos
2. **Test All 14 Bugs** - Verify they work on Vercel
3. **Share Preview URLs** - Send to clients before going to production
4. **Monitor Cold Starts** - First load may be slow
5. **Document Known Issues** - Serverless limitations

### For Production Use

1. **Switch to Postgres** - For data persistence
2. **Enable Analytics** - Track performance
3. **Set Up Monitoring** - Use Vercel logging
4. **Custom Domain** - Professional appearance
5. **Password Protection** - Limit access if needed

### Security Notes

**This Demo Has Intentional Vulnerabilities:**
- XSS vulnerability (Bug #1)
- SQL Injection (Bug #14)
- Plain text passwords (Bug #13)

**If Deploying Publicly:**
1. **Password protect** the deployment (Pro plan)
2. **Add disclaimer** on homepage about intentional bugs
3. **Don't collect real data**
4. **Monitor for abuse**
5. **Consider time-limited deployments**

---

## Next Steps

### After Deployment

1. Test all features on live URL
2. Verify all 14 bugs are reproducible
3. Share preview URL for feedback
4. Deploy to production when ready
5. Add custom domain (optional)
6. Set up monitoring/analytics

### Going Further

- **CI/CD:** Integrate with GitHub for auto-deploy
- **Environment Variables:** Add via `vercel env`
- **Team Collaboration:** Invite team members
- **A/B Testing:** Use Vercel Edge Config
- **Analytics:** Enable Web Analytics

### Resources

- **This README:** Full project documentation
- **BUG_CATALOG.md:** Detailed bug information
- **Vercel Docs:** https://vercel.com/docs
- **Flask on Vercel:** https://vercel.com/docs/frameworks/flask

---

## Support

### Getting Help

**Vercel Issues:**
- Documentation: https://vercel.com/docs
- Community: https://github.com/vercel/vercel/discussions
- Support: https://vercel.com/support

**Application Issues:**
- Review BUG_CATALOG.md for intentional bugs
- Check tests/README.md for test documentation
- Review app/routes.py for bug implementations

**Deployment Checklist:**
- [ ] Vercel CLI installed (`vercel --version`)
- [ ] Logged in (`vercel login`)
- [ ] vercel.json present in project root
- [ ] api/index.py exists and correct
- [ ] requirements.txt includes Flask dependencies
- [ ] Deployed to preview (`vercel`)
- [ ] Tested on preview URL
- [ ] Deployed to production (`vercel --prod`)
- [ ] All 14 bugs verified on live site

---

## Summary

**Deploying this e-commerce demo to Vercel is:**
- Quick (3 commands to deploy)
- Free (generous free tier)
- Perfect for demos (auto-reset database)
- Scalable (handles traffic spikes)
- Professional (HTTPS, CDN, monitoring)

**The SQLite auto-reset behavior is a feature, not a bug!** It keeps your demo clean and all 14 bugs reproducible at all times.

**Happy deploying!**

---

**Pro Tip:** Bookmark your Vercel dashboard and keep `vercel logs` running in a terminal during demos to troubleshoot any issues in real-time.
