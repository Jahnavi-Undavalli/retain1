import re
from werkzeug.security import generate_password_hash

def validate_user_data(data):
    """Validate user creation/update data"""
    if not data:
        return "No data provided"
    
    if 'name' in data and not data['name'].strip():
        return "Name cannot be empty"
    
    if 'email' in data:
        if not data['email'].strip():
            return "Email cannot be empty"
        if not re.match(r"[^@]+@[^@]+\.[^@]+", data['email']):
            return "Invalid email format"
    
    if 'password' in data:
        if len(data['password']) < 8:
            return "Password must be at least 8 characters"
    
    return None

def validate_login_data(data):
    """Validate login data"""
    if not data:
        return "No data provided"
    
    if 'email' not in data or not data['email'].strip():
        return "Email is required"
    
    if 'password' not in data or not data['password'].strip():
        return "Password is required"
    
    return None