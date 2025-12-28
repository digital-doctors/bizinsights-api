"""
Main Flask API server - this is your backend.
Store this as: server/app.py
Run with: python app.py
"""

from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import os
from config import Config
from api_keys import APIKeyManager
from analyzer import DataAnalyzer
from ai_insights import AIInsightsGenerator

app = Flask(__name__)

# Manual CORS handling (no flask-cors needed)
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,X-API-Key')
    response.headers.add('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
    return response

app.config.from_object(Config)

# Initialize components
key_manager = APIKeyManager(Config.SECRET_KEY)
analyzer = DataAnalyzer()
ai_generator = AIInsightsGenerator(Config.COHERE_API_KEY)

# File upload folder
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route('/api/v1/analyze', methods=['POST'])
def analyze_endpoint():
    """Main API endpoint for analysis"""
    
    # Get API key from headers
    api_key = request.headers.get('X-API-Key')
    
    if not api_key:
        return jsonify({
            "success": False,
            "error": "API key required in X-API-Key header"
        }), 401
    
    # Validate API key
    is_valid, key_info = key_manager.validate_key(api_key)
    
    if not is_valid:
        return jsonify({
            "success": False,
            "error": key_info.get("error", "Invalid API key")
        }), 401
    
    # Get uploaded file
    if 'file' not in request.files:
        return jsonify({
            "success": False,
            "error": "No file uploaded"
        }), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({
            "success": False,
            "error": "No file selected"
        }), 400
    
    # Save file temporarily
    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    
    try:
        # Analyze the file
        analysis = analyzer.analyze_file(filepath)
        
        # Generate AI insights
        ai_insights = ai_generator.generate_insights(analysis)
        
        # Build response
        result = {
            "success": True,
            "data": analysis,
            "ai_insights": ai_insights,
            "api_info": {
                "requests_remaining": key_info["request_limit"] - key_info["requests_made"] 
                                     if key_info["request_limit"] != -1 else "unlimited",
                "tier": key_info["tier"]
            }
        }
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Analysis failed: {str(e)}"
        }), 500
    
    finally:
        # Clean up uploaded file
        if os.path.exists(filepath):
            os.remove(filepath)


@app.route('/api/v1/keys/generate', methods=['POST'])
def generate_key_endpoint():
    """Generate a new API key (admin endpoint - add auth in production!)"""
    
    data = request.get_json()
    client_id = data.get('client_id')
    tier = data.get('tier', 'free')
    
    if not client_id:
        return jsonify({
            "success": False,
            "error": "client_id required"
        }), 400
    
    api_key = key_manager.generate_key(client_id, tier)
    
    return jsonify({
        "success": True,
        "api_key": api_key,
        "tier": tier
    }), 201


@app.route('/api/v1/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(
        host='0.0.0.0',
        port=port,
        debug=False
    )