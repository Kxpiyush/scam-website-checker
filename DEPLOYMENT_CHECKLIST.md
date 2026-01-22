# Deployment Checklist

Use this checklist before deploying to ensure everything is ready.

## Pre-Deployment

- [ ] All code is committed to Git
- [ ] Code is pushed to GitHub repository
- [ ] `requirements.txt` includes all dependencies
- [ ] `Procfile` exists and has correct command
- [ ] `runtime.txt` specifies Python version
- [ ] `.env` file is NOT committed (in `.gitignore`)
- [ ] App runs successfully locally

## Files Required for Deployment

- [x] `Procfile` - Start command for Render/Railway
- [x] `runtime.txt` - Python version specification
- [x] `requirements.txt` - All dependencies listed
- [x] `gunicorn_config.py` - Production server config
- [x] `app.py` - Main application file
- [x] `templates/` - HTML templates
- [x] `static/` - Static files (if any)

## Configuration Files

- [x] `render.yaml` - Render blueprint (optional)
- [x] `railway.json` - Railway config (optional)
- [x] `.env.example` - Environment variables template
- [x] `.gitignore` - Excludes sensitive files

## Testing

- [ ] Test website checker functionality
- [ ] Test IP info loading
- [ ] Test error handling
- [ ] Test on mobile device
- [ ] Verify health check endpoint (`/health`)

## Post-Deployment

- [ ] App is accessible at provided URL
- [ ] Health check returns 200 OK
- [ ] Website checker form works
- [ ] IP info loads correctly
- [ ] No errors in deployment logs
- [ ] Custom domain configured (if applicable)

## Performance

- [ ] Response times are acceptable
- [ ] Caching is working (check logs)
- [ ] No excessive API calls
- [ ] Mobile performance is good

## Security

- [ ] Debug mode is disabled in production
- [ ] No sensitive data in code
- [ ] Environment variables used for config
- [ ] HTTPS is enabled (automatic on Render/Railway)

## Monitoring

- [ ] Set up error monitoring (optional)
- [ ] Check logs regularly
- [ ] Monitor API usage/rate limits

## Documentation

- [ ] README.md is up to date
- [ ] DEPLOYMENT.md has correct instructions
- [ ] API endpoints documented

---

**Ready to deploy?** Follow the instructions in [QUICK_START.md](QUICK_START.md) or [DEPLOYMENT.md](DEPLOYMENT.md)
