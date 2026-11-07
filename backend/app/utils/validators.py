import re
from flask import current_app

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_password(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    return True, None

def validate_phone(phone):
    pattern = r'^\+?[\d\s\-\(\)]{7,20}$'
    return bool(re.match(pattern, phone)) if phone else True

def allowed_file(filename):
    allowed = current_app.config.get('ALLOWED_EXTENSIONS', {'jpg', 'jpeg', 'png', 'webp'})
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed

def validate_registration(data):
    errors = {}
    if not data.get('full_name') or len(data['full_name'].strip()) < 2:
        errors['full_name'] = 'Full name is required (min 2 characters)'
    if not data.get('email') or not validate_email(data['email']):
        errors['email'] = 'Valid email is required'
    if not data.get('password'):
        errors['password'] = 'Password is required'
    else:
        valid, msg = validate_password(data['password'])
        if not valid:
            errors['password'] = msg
    if data.get('password') != data.get('confirm_password'):
        errors['confirm_password'] = 'Passwords do not match'
    if data.get('phone') and not validate_phone(data['phone']):
        errors['phone'] = 'Invalid phone number'
    return errors
