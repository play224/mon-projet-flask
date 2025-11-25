import os
from datetime import timedelta

# Chemin de base du projet
basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    """Configuration de base pour ASEGUIM"""
    
    # Clé secrète pour la sécurité (CHANGEZ-LA EN PRODUCTION!)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'aseguim-secret-key-2024-change-this'
    
    # Configuration de la base de données
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'instance', 'aseguim.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configuration des uploads
    UPLOAD_FOLDER = os.path.join(basedir, 'app', 'static', 'uploads')
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100 MB max
    ALLOWED_PHOTO_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    ALLOWED_VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'wmv'}
    ALLOWED_DOCUMENT_EXTENSIONS = {'pdf', 'doc', 'docx', 'ppt', 'pptx', 'xls', 'xlsx'}
    
    # Configuration de session
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    
    # Configuration email (à configurer plus tard)
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    
    # Pagination
    MEMBERS_PER_PAGE = 20
    ACTIVITIES_PER_PAGE = 10
    GALLERY_ITEMS_PER_PAGE = 24
    
    # Montants des cotisations (en MAD)
    COTISATION_MINIMUM = 100  # 100 MAD minimum
    
    # Informations ASEGUIM
    APP_NAME = 'ASEGUIM'
    APP_DESCRIPTION = 'Association des Étudiants Guinéens au Maroc'
    
    # Filières disponibles
    FILIERES = [
        'Médecine',
        'MIP/MI',
        'Architecture',
        'BCG',
        'Génie civil',
        'Génie industrielle',
        'Droit',
        'Commerce et Gestion'
    ]
    
    # Villes/Régions
    VILLES = [
        'Casablanca',
        'Rabat',
        'Marrakech',
        'Kénitra',
        'Fès',
        'Oujda',
        'Tanger',
        'Tétouan',
        'Agadir',
        'Meknès',
        'Béni Mellal',
        'El Jadida',
        'Settat'
    ]
    
    # Postes Bureau Exécutif Central (BEC)
    POSTES_BEC = [
        'Président(e)',
        'Vice-Président(e)',
        'Secrétaire Général(e)',
        'Secrétaire Général Adjoint(e)',
        'Trésorier(ère)',
        'Trésorier(ère) Adjoint(e)',
        'Commissaire aux Comptes',
        'Chargé(e) de Communication',
        'Chargé(e) des Affaires Académiques',
        'Chargé(e) des Affaires Sociales et Culturelles'
    ]
    
    # Postes Bureau Exécutif Régional (BER)
    POSTES_BER = [
        'Coordinateur(trice) Régional(e)',
        'Secrétaire Régional(e)',
        'Trésorier(ère) Régional(e)',
        'Chargé(e) de Communication Régional(e)',
        'Chargé(e) des Affaires Académiques Régional(e)'
    ]


class DevelopmentConfig(Config):
    """Configuration pour le développement"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Configuration pour la production"""
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    """Configuration pour les tests"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


# Configuration par défaut
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}