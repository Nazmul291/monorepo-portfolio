from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import sys
import logging
import json

# Add the parent directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = Flask(__name__)
CORS(app)

# Configure custom JSON encoder for numpy/pandas types
from src.utils.json_encoder import NumpyJSONEncoder
app.json_encoder = NumpyJSONEncoder

# Configure logging
logging.basicConfig(level=logging.INFO)

# Register error handlers
from src.middleware.error_handler import register_error_handlers
register_error_handlers(app)

# Register analytics blueprint
from src.analytics.routes import analytics_bp
app.register_blueprint(analytics_bp)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "service": "flask-backend"}), 200

@app.route('/api/hello', methods=['GET'])
def hello():
    name = request.args.get('name', 'World')
    return jsonify({"message": f"Hello, {name}!"}), 200

@app.route('/api/users', methods=['GET'])
def get_users():
    # Sample users data
    users = [
        {"id": 1, "name": "John Doe", "email": "john@example.com"},
        {"id": 2, "name": "Jane Smith", "email": "jane@example.com"},
        {"id": 3, "name": "Bob Johnson", "email": "bob@example.com"}
    ]
    return jsonify({"users": users}), 200

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    if not data or 'name' not in data or 'email' not in data:
        return jsonify({"error": "Name and email are required"}), 400
    
    # In a real application, you would save this to a database
    new_user = {
        "id": 4,  # This would be auto-generated in a real app
        "name": data['name'],
        "email": data['email']
    }
    return jsonify({"message": "User created", "user": new_user}), 201

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)