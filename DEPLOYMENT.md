# Deployment Guide

This guide will help you deploy the Scam Website Checker app to Render or Railway.

## Prerequisites

- A GitHub account
- Your code pushed to a GitHub repository

## Option 1: Deploy to Render

### Step 1: Create a Render Account
1. Go to [render.com](https://render.com) and sign up
2. Connect your GitHub account

### Step 2: Create a New Web Service
1. Click "New +" → "Web Service"
2. Connect your GitHub repository
3. Configure the service:
   - **Name**: `scam-checker` (or your preferred name)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Plan**: Choose Free or Starter plan

### Step 3: Environment Variables (Optional)
Render will automatically detect the `Procfile` and use it. No additional environment variables are required for basic deployment.

### Step 4: Deploy
1. Click "Create Web Service"
2. Render will automatically build and deploy your app
3. Your app will be available at `https://your-app-name.onrender.com`

### Step 5: Custom Domain (Optional)
1. Go to your service settings
2. Click "Custom Domains"
3. Add your domain and follow DNS configuration instructions

## Option 2: Deploy to Railway

### Step 1: Create a Railway Account
1. Go to [railway.app](https://railway.app) and sign up
2. Connect your GitHub account

### Step 2: Create a New Project
1. Click "New Project"
2. Select "Deploy from GitHub repo"
3. Choose your repository

### Step 3: Configure Deployment
Railway will automatically detect:
- Python runtime from `runtime.txt`
- Dependencies from `requirements.txt`
- Start command from `Procfile`

### Step 4: Environment Variables (Optional)
1. Go to your project settings
2. Click "Variables"
3. Add any custom environment variables if needed

### Step 5: Deploy
1. Railway will automatically deploy on every push to main branch
2. Your app will be available at `https://your-app-name.up.railway.app`

### Step 6: Custom Domain (Optional)
1. Go to your project settings
2. Click "Settings" → "Domains"
3. Add your custom domain

## Production Configuration

### Environment Variables

The app supports the following environment variables:

- `PORT`: Server port (default: 5000, auto-set by Render/Railway)
- `FLASK_DEBUG`: Enable debug mode (default: False)
- `FLASK_ENV`: Environment (production/development)
- `LOG_LEVEL`: Logging level (default: info)

### Caching

The app uses Flask-Caching with SimpleCache by default. For production with high traffic, consider:

1. **Redis Cache** (Recommended for production):
   ```python
   # Update app.py cache_config:
   cache_config = {
       'CACHE_TYPE': 'RedisCache',
       'CACHE_REDIS_URL': os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
   }
   ```

2. **Add Redis to your deployment**:
   - Render: Add a Redis service from the dashboard
   - Railway: Add Redis from the marketplace

### Monitoring

The app includes a health check endpoint at `/health` for monitoring:

```bash
curl https://your-app-url/health
```

Response:
```json
{"status": "healthy", "service": "scam-checker"}
```

## Post-Deployment Checklist

- [ ] Verify the app is accessible at the provided URL
- [ ] Test the website checker functionality
- [ ] Check IP info loading
- [ ] Monitor logs for any errors
- [ ] Set up custom domain (if needed)
- [ ] Configure Redis cache (optional, for high traffic)
- [ ] Set up monitoring/alerting (optional)

## Troubleshooting

### Build Fails
- Check that `requirements.txt` includes all dependencies
- Verify Python version in `runtime.txt` matches your local version
- Check build logs for specific error messages

### App Crashes on Startup
- Check logs for error messages
- Verify `Procfile` has correct command: `web: gunicorn app:app`
- Ensure `gunicorn` is in `requirements.txt`

### Slow Performance
- Consider upgrading to a paid plan for better resources
- Enable Redis caching for better performance
- Check external API rate limits (ipapi.co, WHOIS)

### API Errors
- Verify external APIs (ipapi.co) are accessible
- Check rate limits on external services
- Review error logs for specific API failures

## Support

For issues specific to:
- **Render**: Check [Render Documentation](https://render.com/docs)
- **Railway**: Check [Railway Documentation](https://docs.railway.app)
- **App Issues**: Review logs and check error messages

## Security Notes

- Never commit `.env` file with sensitive data
- Use environment variables for sensitive configuration
- Keep dependencies updated for security patches
- Enable HTTPS (automatic on Render/Railway)
