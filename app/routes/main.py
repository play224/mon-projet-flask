from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.models import User, ProjetActivite, Transaction, Bureau
from app import db
from sqlalchemy import func

bp = Blueprint('main', __name__)


@bp.route('/')
def index():
    """Page d'accueil publique"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    # Statistiques générales pour la page d'accueil
    stats = {
        'total_membres': User.query.filter_by(statut='actif').count(),
        'total_villes': Bureau.query.filter_by(type='regional', actif=True).count(),
        'total_activites': ProjetActivite.query.filter_by(statut='termine').count()
    }
    
    # Prochaines activités
    prochaines_activites = ProjetActivite.query\
        .filter_by(statut='planifie', visibilite='public')\
        .order_by(ProjetActivite.date_debut)\
        .limit(3)\
        .all()
    
    return render_template('index.html', 
                         stats=stats,
                         activites=prochaines_activites)


@bp.route('/dashboard')
@login_required
def dashboard():
    """Tableau de bord personnalisé selon le rôle"""
    user = current_user
    
    # Statistiques personnalisées
    stats = {}
    
    if user.role in ['admin', 'bec']:
        # Statistiques globales pour admin et BEC
        stats['total_membres'] = User.query.filter_by(statut='actif').count()
        stats['total_activites'] = ProjetActivite.query.count()
        
        # Statistiques financières
        cotisations_validees = db.session.query(func.sum(Transaction.montant_paye))\
            .filter_by(statut='valide').scalar() or 0
        stats['total_cotisations'] = cotisations_validees
        
        # Cotisations en attente de validation
        stats['paiements_en_attente'] = Transaction.query.filter_by(statut='en_attente').count()
        
    elif user.role == 'ber':
        # Statistiques régionales pour les BER
        if user.poste_actuel and user.poste_actuel.bureau.type == 'regional':
            bureau = user.poste_actuel.bureau
            stats['membres_region'] = User.query.filter_by(ville_id=bureau.ville_id, statut='actif').count()
            stats['activites_region'] = ProjetActivite.query.filter_by(organisateur_id=bureau.id).count()
    
    # Activités récentes
    activites_recentes = ProjetActivite.query\
        .order_by(ProjetActivite.date_creation.desc())\
        .limit(5)\
        .all()
    
    # Mes participations
    mes_participations = user.participations[:5] if hasattr(user, 'participations') else []
    
    # Statut de paiement de l'utilisateur
    mes_cotisations = Transaction.query\
        .filter_by(utilisateur_id=user.id)\
        .order_by(Transaction.date_paiement.desc())\
        .limit(3)\
        .all()
    
    return render_template('dashboard.html',
                         stats=stats,
                         activites=activites_recentes,
                         participations=mes_participations,
                         cotisations=mes_cotisations)


@bp.route('/about')
def about():
    """Page À propos d'ASEGUIM"""
    return render_template('about.html')


@bp.route('/contact')
def contact():
    """Page de contact"""
    bec = Bureau.query.filter_by(type='central').first()
    bureaux_regionaux = Bureau.query.filter_by(type='regional', actif=True).all()
    
    return render_template('contact.html',
                         bec=bec,
                         bureaux_regionaux=bureaux_regionaux)