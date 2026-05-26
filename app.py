import os
import logging

from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

from config import Config

db = SQLAlchemy()

migrate = Migrate()

logging.basicConfig(level=logging.INFO)


def create_app(config_class=Config):

    app = Flask(__name__)

    app.config.from_object(config_class)

    # =========================
    # UPLOAD SETTINGS
    # =========================

    app.config['UPLOAD_FOLDER'] = os.path.join(
        os.getcwd(),
        'uploads'
    )

    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # =========================
    # INIT EXTENSIONS
    # =========================

    db.init_app(app)

    migrate.init_app(app, db)

    CORS(app)

    # =========================
    # BLUEPRINTS
    # =========================

    from routes.main import main_bp
    from routes.resume_routes import resume_bp
    from routes.job_routes import job_bp
    from routes.match_routes import match_bp

    app.register_blueprint(main_bp)

    app.register_blueprint(
        resume_bp,
        url_prefix='/api/resumes'
    )

    app.register_blueprint(
        job_bp,
        url_prefix='/api/jobs'
    )

    app.register_blueprint(
        match_bp,
        url_prefix='/api/match'
    )

    # =========================
    # ERROR HANDLERS
    # =========================

    @app.errorhandler(404)
    def not_found(e):

        return jsonify({
            'success': False,
            'error': 'Not found'
        }), 404

    @app.errorhandler(413)
    def too_large(e):

        return jsonify({
            'success': False,
            'error': 'File too large (max 16MB)'
        }), 413

    @app.errorhandler(500)
    def server_error(e):

        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

    # =========================
    # SECURITY HEADERS
    # =========================

    @app.after_request
    def security_headers(response):

        response.headers['X-Content-Type-Options'] = 'nosniff'

        response.headers['X-Frame-Options'] = 'DENY'

        response.headers['X-XSS-Protection'] = '1; mode=block'

        return response

    # =========================
    # CREATE DB
    # =========================

    with app.app_context():

        db.create_all()

        print('✅ Database ready')

    return app