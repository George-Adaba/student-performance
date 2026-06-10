import jwt
import bcrypt
from datetime import datetime, timedelta
from functools import wraps
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, g, make_response
from flask import current_app
from supabase_client import supabase

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


def hash_password(password):
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(password, password_hash):
    """Verify a password against a bcrypt hash."""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))


def create_jwt_token(user_id, role, remember_me=False):
    """
    Create a JWT token.
    
    Args:
        user_id: student_id or lecturer_id
        role: 'student' or 'lecturer'
        remember_me: if True, set expiry to 30 days; else 2 hours
    
    Returns:
        tuple: (token_string, cookie_max_age_seconds_or_None)
    """
    if remember_me:
        expiry_hours = current_app.config['JWT_EXPIRY_DAYS_REMEMBER'] * 24
    else:
        expiry_hours = current_app.config['JWT_EXPIRY_HOURS']
    
    now = datetime.utcnow()
    expiry_time = now + timedelta(hours=expiry_hours)
    
    payload = {
        # PyJWT validates `sub` as a string during decode.
        'sub': str(user_id),
        'role': role,
        'exp': int(expiry_time.timestamp()),
        'iat': int(now.timestamp()),
    }
    
    token = jwt.encode(
        payload,
        current_app.config['JWT_SECRET_KEY'],
        algorithm='HS256'
    )
    
    cookie_max_age = current_app.config['JWT_EXPIRY_DAYS_REMEMBER'] * 24 * 60 * 60 if remember_me else None
    return token, cookie_max_age


def decode_jwt_token(token):
    """
    Decode and verify a JWT token.
    
    Returns:
        dict: payload if valid, or None if invalid/expired
    """
    try:
        payload = jwt.decode(
            token,
            current_app.config['JWT_SECRET_KEY'],
            algorithms=['HS256']
        )
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def get_token_from_cookie():
    """Extract JWT token from request cookies."""
    return request.cookies.get('token')


def set_auth_cookie(response, token, max_age):
    """Set the JWT auth cookie with environment-appropriate security flags."""
    response.set_cookie(
        'token',
        token,
        max_age=max_age,
        httponly=True,
        secure=current_app.config.get('SESSION_COOKIE_SECURE', False),
        samesite='Lax',
    )
    return response


def find_role_by_email(email):
    """
    Return ('student' | 'lecturer', None) if the email exists, else (None, error_message).
    """
    try:
        student_response = (
            supabase.table('students')
            .select('student_id')
            .eq('email', email)
            .execute()
        )
        if student_response.data:
            return 'student', None
    except Exception as exc:
        current_app.logger.exception('Student lookup failed for %s: %s', email, exc)
        return None, 'Unable to verify account. Please try again.'

    try:
        lecturer_response = (
            supabase.table('lecturers')
            .select('lecturer_id')
            .eq('email', email)
            .execute()
        )
        if lecturer_response.data:
            return 'lecturer', None
    except Exception as exc:
        current_app.logger.exception('Lecturer lookup failed for %s: %s', email, exc)
        return None, 'Unable to verify account. Please try again.'

    return None, 'Email not found'


def render_login_error(email, error, status_code=401, show_password=True, role=None):
    """Re-render login page while keeping the password step visible."""
    return (
        render_template(
            'auth/login.html',
            error=error,
            show_password=show_password,
            detected_role=role,
            email=email,
        ),
        status_code,
    )


def redirect_after_login(role):
    """Redirect to the appropriate dashboard based on role."""
    if role == 'student':
        return redirect(url_for('student.dashboard'))
    elif role == 'lecturer':
        return redirect(url_for('lecturer.dashboard'))
    else:
        return redirect(url_for('auth.login'))


def login_required(role):
    """
    Decorator to protect routes that require authentication.
    - Reads JWT from cookie
    - Verifies signature and expiry
    - Checks role matches
    - Sets g.user_id and g.role on success
    - Silently refreshes token if valid but expires within 24 hours
    - Redirects to /auth/login on failure
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            token = get_token_from_cookie()
            
            if not token:
                return redirect(url_for('auth.login'))
            
            payload = decode_jwt_token(token)
            if not payload:
                return redirect(url_for('auth.login'))
            
            # Check role matches
            if payload.get('role') != role:
                return redirect(url_for('auth.login'))
            
            # Set global user context
            try:
                g.user_id = int(payload['sub'])
            except (TypeError, ValueError):
                return redirect(url_for('auth.login'))
            g.role = payload['role']
            
            # Check if token expires within 24 hours and refresh if needed
            exp_time = datetime.fromtimestamp(payload['exp'])
            now = datetime.utcnow()
            time_until_exp = exp_time - now
            
            if time_until_exp < timedelta(hours=24) and time_until_exp > timedelta(0):
                # Issue new token with same payload but fresh expiry
                new_token, max_age = create_jwt_token(g.user_id, g.role, remember_me=False)
                response = make_response(f(*args, **kwargs))
                set_auth_cookie(response, new_token, max_age)
                return response
            
            return f(*args, **kwargs)
        
        return decorated_function
    
    return decorator


@auth_bp.route('/login', methods=['GET'])
def login():
    """
    GET /auth/login
    
    Check for valid existing JWT cookie first — if found, call
    redirect_after_login(role) immediately without showing the form.
    Otherwise render auth/login.html
    """
    token = get_token_from_cookie()
    if token:
        payload = decode_jwt_token(token)
        if payload:
            role = payload.get('role')
            return redirect_after_login(role)
    
    return render_template('auth/login.html')


@auth_bp.route('/detect-role', methods=['GET'])
def detect_role():
    """
    GET /auth/detect-role?email=
    
    Check email against students table first, then lecturers table.
    Return JSON: {role: "student"}, {role: "lecturer"}, or
    {role: null, error: "Email not found"}
    
    This endpoint requires no authentication.
    """
    email = request.args.get('email', '').strip()
    
    if not email:
        return jsonify({'role': None, 'error': 'Email is required'}), 400

    role, error = find_role_by_email(email)
    if role:
        return jsonify({'role': role}), 200

    return jsonify({'role': None, 'error': error or 'Email not found'}), 404


@auth_bp.route('/login', methods=['POST'])
def login_post():
    """
    POST /auth/login
    
    Accept email, password, remember_me (bool) from form.
    Detect role from email (same logic as detect-role endpoint).
    Validate password against correct table using bcrypt.
    On success: create JWT payload {sub: user_id, role: "student" or "lecturer"}.
    If remember_me is true: JWT expiry = 30 days, set cookie with
    max_age = 2592000.
    If remember_me is false: JWT expiry = 2 hours, set cookie with no max_age
    (session cookie, deleted when browser closes).
    Call redirect_after_login(role) on success.
    On failure: re-render login.html with error message.
    """
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')
    remember_me = request.form.get('remember_me') == 'on'

    if not email:
        return render_login_error('', 'Email is required', status_code=400, show_password=False)

    if not password:
        role, lookup_error = find_role_by_email(email)
        if not role:
            return render_login_error(
                email,
                lookup_error or 'No account found with this email',
                status_code=401,
                show_password=False,
            )
        return render_login_error(email, 'Password is required', role=role)

    role, lookup_error = find_role_by_email(email)
    if not role:
        return render_login_error(
            email,
            lookup_error or 'No account found with this email',
            status_code=401,
            show_password=False,
        )

    table = 'students' if role == 'student' else 'lecturers'
    id_field = 'student_id' if role == 'student' else 'lecturer_id'

    try:
        user_response = (
            supabase.table(table)
            .select(f'{id_field}, password_hash')
            .eq('email', email)
            .execute()
        )
    except Exception as exc:
        current_app.logger.exception('Login lookup failed for %s: %s', email, exc)
        return render_login_error(
            email,
            'Unable to sign in right now. Please try again.',
            role=role,
        )

    if not user_response.data:
        return render_login_error(
            email,
            'No account found with this email',
            status_code=401,
            show_password=False,
        )

    user = user_response.data[0]
    password_hash = user.get('password_hash')
    if not password_hash:
        current_app.logger.error('Missing password_hash for %s (%s)', email, role)
        return render_login_error(
            email,
            'Account is not configured for login. Contact support.',
            role=role,
        )

    try:
        password_ok = verify_password(password, password_hash)
    except (ValueError, TypeError) as exc:
        current_app.logger.exception('Invalid stored password hash for %s: %s', email, exc)
        return render_login_error(
            email,
            'Account password is invalid. Please reset your password.',
            role=role,
        )

    if not password_ok:
        return render_login_error(email, 'Invalid email or password', role=role)

    token, max_age = create_jwt_token(user[id_field], role, remember_me)
    response = redirect_after_login(role)
    set_auth_cookie(response, token, max_age)
    return response


@auth_bp.route('/logout', methods=['GET'])
def logout():
    """
    GET /auth/logout
    
    Clear the token cookie. Redirect to /.
    """
    response = redirect(url_for('home'))
    response.delete_cookie('token', samesite='Lax')
    return response

