from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import config
import os

# Initialisation des extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()


def create_app(config_name='default'):
    """Factory pour créer l'application Flask"""
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialiser les extensions avec l'app
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    
    # Configuration de Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'
    login_manager.login_message_category = 'info'
    
    # Créer les dossiers nécessaires
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'photos'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'videos'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'documents'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'profils'), exist_ok=True)
    os.makedirs('instance', exist_ok=True)
    
    # Enregistrer les blueprints (routes)
    from app.routes import auth, main, members, finances, gallery, activities, courses, meetings
    
    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)
    app.register_blueprint(members.bp)
    app.register_blueprint(finances.bp)
    app.register_blueprint(gallery.bp)
    app.register_blueprint(activities.bp)
    app.register_blueprint(courses.bp)
    app.register_blueprint(meetings.bp)
    
    # Contexte pour les templates
    @app.context_processor
    def inject_config():
        """Injecter des variables dans tous les templates"""
        return {
            'APP_NAME': app.config['APP_NAME'],
            'APP_DESCRIPTION': app.config['APP_DESCRIPTION']
        }
    
    return app