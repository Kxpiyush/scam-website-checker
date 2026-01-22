# Quick Start Guide

## Local Development

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python app.py

# 3. Open browser
# Navigate to http://localhost:5000
```

## Deploy to Render (5 minutes)

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Ready for deployment"
   git push origin main
   ```

2. **Create Render Service**
   - Go to [render.com](https://render.com)
   - Click "New +" → "Web Service"
   - Connect your GitHub repo
   - Render auto-detects everything!
   - Click "Create Web Service"

3. **Done!** Your app is live at `https://your-app.onrender.com`

## Deploy to Railway (5 minutes)

1. **Push to GitHub** (same as above)

2. **Create Railway Project**
   - Go to [railway.app](https://railway.app)
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository

3. **Done!** Railway auto-deploys. Your app is live!

## What Gets Auto-Detected

Both platforms automatically detect:
- ✅ Python version from `runtime.txt`
- ✅ Dependencies from `requirements.txt`
- ✅ Start command from `Procfile`
- ✅ Port from environment (auto-set)

## Health Check

After deployment, test the health endpoint:
```bash
curl https://your-app-url/health
```

Should return:
```json
{"status": "healthy", "service": "scam-checker"}
```

## Troubleshooting

**Build fails?**
- Check `requirements.txt` has all dependencies
- Verify Python version in `runtime.txt`

**App won't start?**
- Check logs in Render/Railway dashboard
- Verify `Procfile` contains: `web: gunicorn app:app --config gunicorn_config.py`

**Need help?**
- See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed guide
- Check platform-specific docs (Render/Railway)
