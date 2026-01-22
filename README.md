# Scam Website Checker & IP Lookup

A Flask web application that helps users verify website safety and check IP information. The app analyzes websites for security risks including HTTPS status, domain age, WHOIS privacy, and country of registration.

## Features

- 🔒 **Website Safety Analysis**: Check HTTPS status, domain age, and WHOIS information
- 📊 **Safety Score Calculation**: Get a 0-100 safety score with risk level classification
- 🌐 **IP Information Lookup**: Automatically display visitor IP details
- ⚡ **Fast Performance**: Optimized with caching and minimal API calls
- 📱 **Mobile-First Design**: Responsive UI built with Tailwind CSS
- 🚀 **Production Ready**: Configured for deployment on Render or Railway

## Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML, JavaScript, Tailwind CSS
- **Caching**: Flask-Caching
- **APIs**: ipapi.co, WHOIS
- **Server**: Gunicorn (production)

## Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd scam-checker
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

### Environment Variables (Optional)

Create a `.env` file (see `.env.example`):
```env
FLASK_DEBUG=True
PORT=5000
LOG_LEVEL=info
```

## Deployment

### Deploy to Render or Railway

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions.

**Quick Deploy:**
1. Push your code to GitHub
2. Connect your repository to Render or Railway
3. The platform will auto-detect the configuration
4. Your app will be live in minutes!

## Project Structure

```
scam-checker/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── Procfile              # Deployment configuration
├── runtime.txt           # Python version
├── gunicorn_config.py    # Gunicorn configuration
├── .env.example          # Environment variables template
├── DEPLOYMENT.md         # Deployment guide
├── templates/            # HTML templates
│   ├── index.html
│   └── about.html
└── static/               # Static files
    └── style.css
```

## API Endpoints

### `GET /`
Homepage with website checker form

### `GET /api/ip-info`
Get visitor's IP information
- Returns: IP, city, country, ISP, timezone

### `POST /api/check-website`
Analyze a website URL
- **Request Body**: `{"url": "https://example.com"}`
- **Response**: Safety score, HTTPS status, domain age, country, WHOIS privacy

### `GET /health`
Health check endpoint for monitoring

## Safety Score Calculation

The safety score starts at 100 and deducts points for:
- **Domain Age < 6 months**: -30 points
- **No HTTPS**: -25 points
- **WHOIS Privacy Enabled**: -20 points
- **High-Risk Country**: -15 points

**Risk Levels:**
- **Safe**: 70-100 points
- **Medium Risk**: 40-69 points
- **High Risk**: 0-39 points

## Performance Optimizations

- ✅ Server-side caching (IP info, WHOIS data)
- ✅ Client-side sessionStorage caching
- ✅ Optimized API calls (HEAD requests for HTTPS)
- ✅ Request timeouts and error handling
- ✅ Mobile-optimized JavaScript

## Dependencies

- Flask 3.0.0
- Flask-Caching 2.1.0
- requests 2.31.0
- python-whois 0.8.0
- gunicorn 21.2.0 (production)

## License

This project is open source and available for use.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For deployment issues, see [DEPLOYMENT.md](DEPLOYMENT.md).

For app issues, check the logs and error messages.
