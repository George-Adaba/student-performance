from flask import Flask, render_template, jsonify
from datetime import datetime
from config import Config
from routes.auth import auth_bp
from routes.student import student_bp
from routes.lecturer import lecturer_bp


def create_app():
    """Application factory."""
    app = Flask(__name__)
    
    # Load config
    app.config.from_object(Config)
    if app.debug and not app.config.get('SESSION_COOKIE_SECURE'):
        app.config['SESSION_COOKIE_SECURE'] = False
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(lecturer_bp)
    
    # Home route
    @app.route('/', methods=['GET'])
    def home():
        return render_template('home.html')

    @app.route('/health/version', methods=['GET'])
    def health_version():
        """Simple runtime marker to confirm active code version."""
        return jsonify({
            'status': 'ok',
            'version': 'login-fix-2026-06-02-v3',
            'utc': datetime.utcnow().isoformat() + 'Z',
        }), 200
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
