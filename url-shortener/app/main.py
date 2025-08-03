from flask import Flask, request, jsonify, redirect
from datetime import datetime
import secrets
from .database import init_db, get_db
from .models import UrlMapping
from .validators import validate_url

app = Flask(__name__)
app.config['DATABASE'] = 'url_shortener.db'

# Initialize database
init_db(app)

@app.route('/')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "URL Shortener API"
    })

@app.route('/api/health')
def api_health():
    return jsonify({
        "status": "ok",
        "message": "URL Shortener API is running"
    })

@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    """Create a short URL"""
    db = get_db()
    data = request.get_json()
    
    if not data or 'url' not in data:
        return jsonify({"error": "URL is required"}), 400
    
    original_url = data['url']
    
    if not validate_url(original_url):
        return jsonify({"error": "Invalid URL format"}), 400
    
    # Generate unique short code
    while True:
        short_code = secrets.token_urlsafe(4)[:6]
        if not UrlMapping.get(db, short_code):
            break
    
    # Store mapping
    UrlMapping.create(
        db=db,
        short_code=short_code,
        original_url=original_url,
        created_at=datetime.utcnow()
    )
    
    return jsonify({
        "short_code": short_code,
        "short_url": f"{request.host_url}{short_code}"
    }), 201

@app.route('/<short_code>')
def redirect_short(short_code):
    """Redirect to original URL"""
    db = get_db()
    mapping = UrlMapping.get(db, short_code)
    
    if not mapping:
        return jsonify({"error": "Short URL not found"}), 404
    
    # Increment click count
    UrlMapping.increment_clicks(db, short_code)
    
    return redirect(mapping['original_url'])

@app.route('/api/stats/<short_code>')
def get_stats(short_code):
    """Get URL statistics"""
    db = get_db()
    mapping = UrlMapping.get(db, short_code)
    
    if not mapping:
        return jsonify({"error": "Short URL not found"}), 404
    
    return jsonify({
        "original_url": mapping['original_url'],
        "clicks": mapping['clicks'],
        "created_at": mapping['created_at']
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)