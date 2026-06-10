import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration."""
    SUPABASE_URL = os.getenv('SUPABASE_URL')
    SUPABASE_KEY = os.getenv('SUPABASE_KEY')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'dev-secret-change-in-production')
    JWT_EXPIRY_HOURS = 2
    JWT_EXPIRY_DAYS_REMEMBER = 30
    JSON_SORT_KEYS = False
    # Secure cookies require HTTPS; keep False for local http://localhost development
    SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'false').lower() in (
        '1', 'true', 'yes',
    )
