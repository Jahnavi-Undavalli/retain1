from flask import Flask, request, jsonify
from models.user import User
from services.auth import AuthService
from utils.validators import validate_user_data
import logging
import re
app = Flask(__name__)
app.config.from_pyfile('config.py')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/')
def home():
    return jsonify({"status": "healthy"}), 200

@app.route('/users', methods=['GET'])
def get_all_users():
    try:
        users = User.get_all()
        return jsonify([user.to_dict() for user in users]), 200
    except Exception as e:
        logger.error(f"Error fetching users: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        user = User.get_by_id(user_id)
        if user:
            return jsonify(user.to_dict()), 200
        return jsonify({"error": "User not found"}), 404
    except Exception as e:
        logger.error(f"Error fetching user {user_id}: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/users', methods=['POST'])
def create_user():
    try:
        data = request.get_json()
        validation_error = validate_user_data(data)
        if validation_error:
            return jsonify({"error": validation_error}), 400
            
        if User.get_by_email(data['email']):
            return jsonify({"error": "Email already exists"}), 409
            
        user = User.create(
            name=data['name'],
            email=data['email'],
            password=data['password']
        )
        return jsonify(user.to_dict()), 201
    except Exception as e:
        logger.error(f"Error creating user: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/user/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    try:
        data = request.get_json()
        if data is None:  # Changed from 'if not data'
            return jsonify({"error": "No data provided"}), 400
            
        # Validate update data
        if 'name' in data and not data['name'].strip():
            return jsonify({"error": "Name cannot be empty"}), 400
        if 'email' in data and not re.match(r"[^@]+@[^@]+\.[^@]+", data['email']):
            return jsonify({"error": "Invalid email format"}), 400
            
        user = User.get_by_id(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404
            
        # Only update if we have valid fields
        if not any(key in data for key in ['name', 'email']):
            return jsonify({"error": "No valid fields to update"}), 400
            
        updated_user = user.update(data)
        return jsonify(updated_user.to_dict()), 200
    except Exception as e:
        logger.error(f"Error updating user {user_id}: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/user/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        user = User.get_by_id(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404
            
        user.delete()
        logger.info(f"User {user_id} deleted successfully")
        return jsonify({"message": "User deleted"}), 200
    except Exception as e:
        logger.error(f"Error deleting user {user_id}: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/search', methods=['GET'])
def search_users():
    try:
        name = request.args.get('name')
        if not name:
            return jsonify({"error": "Name parameter is required"}), 400
            
        users = User.search_by_name(name)
        return jsonify([user.to_dict() for user in users]), 200
    except Exception as e:
        logger.error(f"Error searching users: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        if not data or 'email' not in data or 'password' not in data:
            return jsonify({"error": "Email and password are required"}), 400
            
        user = AuthService.authenticate(data['email'], data['password'])
        if user:
            return jsonify({
                "status": "success",
                "user_id": user.id,
                "name": user.name
            }), 200
        return jsonify({"status": "failed", "error": "Invalid credentials"}), 401
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(host=app.config['HOST'], port=app.config['PORT'])