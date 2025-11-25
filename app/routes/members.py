from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import User, Filiere, Ville, Bureau, MembreBureau
from sqlalchemy import or_

bp = Blueprint('members', __name__, url_prefix='/members')


@bp.route('/')
@login_required
def annuaire():
    """Annuaire des membres avec filtres"""
    # Récupérer les paramètres de recherche
    search = request.args.get('search', '')
    filiere_id = request.args.get('filiere', type=int)
    ville_id = request.args.get('ville', type=int)
    statut = request.args.get('statut', 'actif')
    page = request.args.get('page', 1, type=int)
    
    # Query de base
    query = User.query
    
    # Appliquer les filtres
    if search:
        search_filter = f'%{search}%'
        query = query.filter(
            or_(
                User.prenom.ilike(search_filter),
                User.nom.ilike(search_filter),
                User.email.ilike(search_filter)
            )
        )
    
    if filiere_id:
        query = query.filter_by(filiere_id=filiere_id)
    
    if ville_id:
        query = query.filter_by(ville_id=ville_id)
    
    if statut:
        query = query.filter_by(statut=statut)
    
    # Pagination
    per_page = 20
    membres = query.order_by(User.nom, User.prenom).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Données pour les filtres
    filieres = Filiere.query.order_by(Filiere.nom).all()
    villes = Ville.query.order_by(Ville.nom).all()
    
    return render_template('members/annuaire.html',
                         membres=membres,
                         filieres=filieres,
                         villes=villes,
                         search=search,
                         filiere_id=filiere_id,
                         ville_id=ville_id,
                         statut=statut)


@bp.route('/profile/<int:user_id>')
@login_required
def profile(user_id):
    """Profil détaillé d'un membre"""
    user = User.query.get_or_404(user_id)
    
    # Récupérer les activités du membre
    participations = user.participations[:10] if hasattr(user, 'participations') else []
    
    # Récupérer les cotisations
    cotisations = user.transactions[:5] if hasattr(user, 'transactions') else []
    
    return render_template('members/profile.html',
                         user=user,
                         participations=participations,
                         cotisations=cotisations)


@bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Modifier son propre profil"""
    if request.method == 'POST':
        current_user.prenom = request.form.get('prenom')
        current_user.nom = request.form.get('nom')
        current_user.telephone = request.form.get('telephone')
        current_user.adresse = request.form.get('adresse')
        
        filiere_id = request.form.get('filiere_id', type=int)
        if filiere_id:
            current_user.filiere_id = filiere_id
        
        ville_id = request.form.get('ville_id', type=int)
        if ville_id:
            current_user.ville_id = ville_id
        
        annee_etude = request.form.get('annee_etude', type=int)
        if annee_etude:
            current_user.annee_etude = annee_etude
        
        current_user.etablissement = request.form.get('etablissement')
        current_user.genre = request.form.get('genre')
        
        db.session.commit()
        flash('Profil mis à jour avec succès !', 'success')
        return redirect(url_for('members.profile', user_id=current_user.id))
    
    filieres = Filiere.query.order_by(Filiere.nom).all()
    villes = Ville.query.order_by(Ville.nom).all()
    
    return render_template('members/edit_profile.html',
                         filieres=filieres,
                         villes=villes)


@bp.route('/bureaux')
@login_required
def bureaux():
    """Liste des bureaux (BEC et BER)"""
    bec = Bureau.query.filter_by(type='central').first()
    bers = Bureau.query.filter_by(type='regional', actif=True)\
        .order_by(Bureau.nom).all()
    
    return render_template('members/bureaux.html',
                         bec=bec,
                         bers=bers)


@bp.route('/bureau/<int:bureau_id>')
@login_required
def bureau_detail(bureau_id):
    """Détails d'un bureau avec ses membres"""
    bureau = Bureau.query.get_or_404(bureau_id)
    
    # Récupérer les membres actifs du bureau
    membres_bureau = MembreBureau.query\
        .filter_by(bureau_id=bureau_id)\
        .filter(MembreBureau.date_fin.is_(None))\
        .join(MembreBureau.poste)\
        .order_by(MembreBureau.poste.has(ordre=1))\
        .all()
    
    return render_template('members/bureau_detail.html',
                         bureau=bureau,
                         membres_bureau=membres_bureau)