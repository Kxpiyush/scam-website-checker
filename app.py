from flask import Flask, render_template, jsonify, request
from flask_caching import Cache
import requests
import whois
from urllib.parse import urlparse
from datetime import datetime
import hashlib
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configure caching - SimpleCache for development, Redis/Memcached for production
cache_config = {
    'CACHE_TYPE': 'SimpleCache',
    'CACHE_DEFAULT_TIMEOUT': 300  # 5 minutes default
}
app.config.from_mapping(cache_config)
cache = Cache(app)

# High-risk countries list (commonly associated with cybercrime)
HIGH_RISK_COUNTRIES = {
    'Russia', 'Russian Federation',
    'China', 'People\'s Republic of China',
    'North Korea', 'Democratic People\'s Republic of Korea',
    'Iran', 'Islamic Republic of Iran',
    'Nigeria',
    'Romania',
    'Ukraine',
    'Bulgaria',
    'Pakistan',
    'Bangladesh',
    'Vietnam',
    'Indonesia',
    'Philippines',
    'Brazil',
    'Turkey'
}

def calculate_safety_score(https_status, domain_age_days, whois_hidden, domain_country):
    """
    Calculate safety score starting at 100, deducting points for risk factors.
    Returns: (score, risk_level)
    """
    score = 100
    
    # Deduct 30 points if domain age < 6 months (180 days)
    if domain_age_days is not None and domain_age_days < 180:
        score -= 30
    
    # Deduct 25 points if no HTTPS
    if https_status and https_status not in ['Available', 'Available (SSL Valid)']:
        score -= 25
    
    # Deduct 20 points if WHOIS privacy enabled
    if whois_hidden is True:
        score -= 20
    
    # Deduct 15 points if high-risk country
    if domain_country and domain_country in HIGH_RISK_COUNTRIES:
        score -= 15
    
    # Ensure score doesn't go below 0
    score = max(0, score)
    
    # Determine risk level
    if score >= 70:
        risk_level = 'Safe'
    elif score >= 40:
        risk_level = 'Medium'
    else:
        risk_level = 'High'
    
    return score, risk_level

@app.route('/')
def index():
    return render_template('index.html')

def fetch_ip_info_cached(ip):
    """Fetch IP information with caching"""
    try:
        response = requests.get(f'https://ipapi.co/{ip}/json/', timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {
                'ip': data.get('ip', 'N/A'),
                'city': data.get('city', 'N/A'),
                'country': data.get('country_name', 'N/A'),
                'isp': data.get('org', 'N/A'),
                'timezone': data.get('timezone', 'N/A')
            }
        return None
    except requests.exceptions.Timeout:
        logger.warning(f'Timeout fetching IP info for {ip}')
        return None
    except requests.exceptions.RequestException as e:
        logger.error(f'Error fetching IP info for {ip}: {str(e)}')
        return None

@app.route('/api/ip-info')
def get_ip_info():
    """Fetch IP information for the visitor with caching"""
    try:
        # Get the visitor's IP address
        if request.headers.get('X-Forwarded-For'):
            ip = request.headers.get('X-Forwarded-For').split(',')[0].strip()
        else:
            ip = request.remote_addr or 'unknown'
        
        # Use cached function with IP-specific key
        cache_key = f'ip_info_{ip}'
        cached_result = cache.get(cache_key)
        
        if cached_result:
            return jsonify(cached_result)
        
        # Fetch fresh data
        result = fetch_ip_info_cached(ip)
        
        if result:
            # Cache for 1 hour per IP
            cache.set(cache_key, result, timeout=3600)
            return jsonify(result)
        else:
            # Return fallback data instead of error
            return jsonify({
                'ip': ip,
                'city': 'N/A',
                'country': 'N/A',
                'isp': 'N/A',
                'timezone': 'N/A'
            })
            
    except Exception as e:
        logger.error(f'Unexpected error in get_ip_info: {str(e)}')
        return jsonify({
            'ip': request.remote_addr if hasattr(request, 'remote_addr') else 'N/A',
            'city': 'N/A',
            'country': 'N/A',
            'isp': 'N/A',
            'timezone': 'N/A'
        })

@app.route('/api/check-website', methods=['POST'])
def check_website():
    """Analyze a website URL and return security information"""
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        # Parse URL to extract domain
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        parsed_url = urlparse(url)
        domain = parsed_url.netloc or parsed_url.path.split('/')[0]
        
        # Remove port if present
        if ':' in domain:
            domain = domain.split(':')[0]
        
        # Remove www. prefix for WHOIS lookup
        if domain.startswith('www.'):
            domain = domain[4:]
        
        if not domain:
            return jsonify({'error': 'Invalid URL format'}), 400
        
        results = {
            'url': url,
            'domain': domain,
            'https_status': None,
            'domain_age': None,
            'domain_age_days': None,
            'domain_country': None,
            'whois_hidden': None,
            'safety_score': None,
            'risk_level': None
        }
        
        # Check HTTPS status with optimized request (HEAD instead of GET, shorter timeout)
        try:
            https_url = f"https://{domain}"
            # Use HEAD request for faster check, fallback to GET if needed
            try:
                response = requests.head(https_url, timeout=5, allow_redirects=True, verify=True)
                if response.status_code < 500:
                    results['https_status'] = 'Available'
                else:
                    # Fallback to GET if HEAD fails
                    response = requests.get(https_url, timeout=5, allow_redirects=True, verify=True)
                    results['https_status'] = 'Available' if response.status_code == 200 else 'Unavailable'
            except requests.exceptions.SSLError:
                results['https_status'] = 'SSL Error'
            except requests.exceptions.Timeout:
                results['https_status'] = 'Timeout'
            except requests.exceptions.ConnectionError:
                results['https_status'] = 'Connection Failed'
        except Exception as e:
            logger.warning(f'HTTPS check error for {domain}: {str(e)}')
            results['https_status'] = 'Error'
        
        # Get WHOIS information with caching
        domain_age_days = None
        domain_country = None
        whois_hidden = None
        
        # Check cache first (WHOIS data doesn't change frequently)
        cache_key = f'whois_{domain.lower()}'
        cached_whois = cache.get(cache_key)
        
        if cached_whois:
            domain_age_days = cached_whois.get('age_days')
            domain_country = cached_whois.get('country')
            whois_hidden = cached_whois.get('hidden')
            results['domain_age'] = cached_whois.get('age_display', 'N/A')
            results['domain_country'] = cached_whois.get('country_display', 'N/A')
            results['whois_hidden'] = whois_hidden
        else:
            # Fetch fresh WHOIS data
            try:
                w = whois.whois(domain)
            
                # Check if WHOIS is hidden
                if not w.domain_name or (isinstance(w.domain_name, list) and not w.domain_name):
                    results['whois_hidden'] = True
                    results['domain_age'] = 'N/A (Hidden)'
                    results['domain_country'] = 'N/A (Hidden)'
                    whois_hidden = True
                    domain_country = None
                else:
                    results['whois_hidden'] = False
                    whois_hidden = False
                    
                    # Get domain country
                    if w.country:
                        if isinstance(w.country, list):
                            domain_country = w.country[0] if w.country else None
                        else:
                            domain_country = w.country
                        results['domain_country'] = domain_country or 'N/A'
                    else:
                        results['domain_country'] = 'N/A'
                    
                    # Calculate domain age
                    age_display = 'N/A'
                    if w.creation_date:
                        if isinstance(w.creation_date, list):
                            creation_date = w.creation_date[0]
                        else:
                            creation_date = w.creation_date
                        
                        if creation_date:
                            if isinstance(creation_date, datetime):
                                domain_age_days = (datetime.now() - creation_date).days
                                age_years = domain_age_days / 365.25
                                if age_years >= 1:
                                    age_display = f"{age_years:.1f} years ({domain_age_days} days)"
                                else:
                                    age_display = f"{domain_age_days} days"
                            else:
                                age_display = str(creation_date)
                    
                    results['domain_age'] = age_display
                
                # Cache WHOIS data for 24 hours (domain info changes infrequently)
                cache.set(cache_key, {
                    'age_days': domain_age_days,
                    'age_display': results['domain_age'],
                    'country': domain_country,
                    'country_display': results['domain_country'],
                    'hidden': whois_hidden
                }, timeout=86400)
                        
            except whois.parser.PywhoisError:
                results['whois_hidden'] = True
                results['domain_age'] = 'N/A (Hidden)'
                results['domain_country'] = 'N/A (Hidden)'
                whois_hidden = True
                # Cache even hidden results to avoid repeated lookups
                cache.set(cache_key, {
                    'age_days': None,
                    'age_display': 'N/A (Hidden)',
                    'country': None,
                    'country_display': 'N/A (Hidden)',
                    'hidden': True
                }, timeout=86400)
            except requests.exceptions.Timeout:
                logger.warning(f'WHOIS timeout for {domain}')
                results['whois_hidden'] = None
                results['domain_age'] = 'Timeout'
                results['domain_country'] = 'Timeout'
            except Exception as e:
                logger.error(f'WHOIS error for {domain}: {str(e)}')
                results['whois_hidden'] = None
                results['domain_age'] = 'Error'
                results['domain_country'] = 'Error'
        
        # Calculate safety score
        safety_score, risk_level = calculate_safety_score(
            results['https_status'],
            domain_age_days,
            whois_hidden,
            domain_country
        )
        
        results['safety_score'] = safety_score
        results['risk_level'] = risk_level
        
        return jsonify(results)
        
    except ValueError as e:
        logger.error(f'Validation error: {str(e)}')
        return jsonify({'error': 'Invalid input data'}), 400
    except Exception as e:
        logger.error(f'Unexpected error in check_website: {str(e)}')
        return jsonify({'error': 'An error occurred while checking the website'}), 500

@app.route('/about')
def about():
    return render_template('about.html')

# Add response compression for mobile performance
@app.after_request
def after_request(response):
    # Enable compression for JSON responses
    if response.content_type == 'application/json':
        response.headers['Cache-Control'] = 'public, max-age=300'
    return response

# Health check endpoint for monitoring
@app.route('/health')
def health_check():
    return jsonify({'status': 'healthy', 'service': 'scam-checker'}), 200

if __name__ == '__main__':
    import os
    # Get port from environment variable (for Render/Railway) or use default
    port = int(os.environ.get('PORT', 5000))
    # Only run in debug mode if explicitly set
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=port)
