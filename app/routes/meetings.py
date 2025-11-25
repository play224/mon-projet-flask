from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Reunion, ParticipationReunion, Bureau, User, DocumentReunion
from datetime import datetime

bp = Blueprint('meetings', __name__, url_prefix='/meetings')


@bp.route('/')
@login_required
def index():
    """Liste de toutes les réunions"""
    # Filtrer par statut
    statut = request.args.get('statut', 'programmee')
    
    # Réunions où l'utilisateur est invité
    mes_reunions = Reunion.query\
        .join(ParticipationReunion)\
        .filter(ParticipationReunion.utilisateur_id == current_user.id)\
        .order_by(Reunion.date_heure.desc())\
        .all()
    
    # Toutes les réunions si membre du bureau
    toutes_reunions = []
    if current_user.role in ['admin', 'bec', 'ber']:
        toutes_reunions = Reunion.query\
            .order_by(Reunion.date_heure.desc())\
            .limit(20)\
            .all()
    
    return render_template('meetings/index.html',
                         mes_reunions=mes_reunions,
                         toutes_reunions=toutes_reunions,
                         statut=statut)


@bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Créer une nouvelle réunion"""
    # Vérifier les permissions
    if current_user.role not in ['admin', 'bec', 'ber']:
        flash('Vous n\'avez pas la permission de créer des réunions.', 'danger')
        return redirect(url_for('meetings.index'))
    
    if request.method == 'POST':
        titre = request.form.get('titre')
        description = request.form.get('description')
        type_reunion = request.form.get('type')
        date_heure_str = request.form.get('date_heure')
        duree = request.form.get('duree', type=int)
        lieu = request.form.get('lieu')
        lien_reunion = request.form.get('lien_reunion')
        plateforme = request.form.get('plateforme')
        ordre_du_jour = request.form.get('ordre_du_jour')
        
        # Convertir la date
        try:
            date_heure = datetime.strptime(date_heure_str, '%Y-%m-%dT%H:%M')
        except:
            flash('Format de date invalide.', 'danger')
            return redirect(url_for('meetings.create'))
        
        # Créer la réunion
        reunion = Reunion(
            titre=titre,
            description=description,
            type=type_reunion,
            createur_id=current_user.id,
            date_heure=date_heure,
            duree_estimee=duree,
            lieu=lieu,
            lien_reunion=lien_reunion,
            plateforme=plateforme,
            ordre_du_jour=ordre_du_jour,
            statut='programmee'
        )
        
        # Associer au bureau si applicable
        if current_user.poste_actuel:
            reunion.bureau_id = current_user.poste_actuel.bureau_id
        
        db.session.add(reunion)
        db.session.commit()
        
        flash('Réunion créée avec succès !', 'success')
        return redirect(url_for('meetings.detail', reunion_id=reunion.id))
    
    bureaux = Bureau.query.filter_by(actif=True).all()
    return render_template('meetings/create.html', bureaux=bureaux)


@bp.route('/<int:reunion_id>')
@login_required
def detail(reunion_id):
    """Détails d'une réunion"""
    reunion = Reunion.query.get_or_404(reunion_id)
    
    # Vérifier si l'utilisateur a accès
    est_participant = any(p.utilisateur_id == current_user.id for p in reunion.participants)
    est_organisateur = reunion.createur_id == current_user.id or current_user.role in ['admin', 'bec']
    
    if not (est_participant or est_organisateur):
        flash('Vous n\'avez pas accès à cette réunion.', 'danger')
        return redirect(url_for('meetings.index'))
    
    # Statut de participation de l'utilisateur
    ma_participation = None
    for p in reunion.participants:
        if p.utilisateur_id == current_user.id:
            ma_participation = p
            break
    
    return render_template('meetings/detail.html',
                         reunion=reunion,
                         ma_participation=ma_participation,
                         est_organisateur=est_organisateur)


@bp.route('/<int:reunion_id>/invite', methods=['GET', 'POST'])
@login_required
def invite(reunion_id):
    """Inviter des participants à une réunion"""
    reunion = Reunion.query.get_or_404(reunion_id)
    
    # Vérifier les permissions
    if reunion.createur_id != current_user.id and current_user.role not in ['admin', 'bec']:
        flash('Vous n\'avez pas la permission d\'inviter des participants.', 'danger')
        return redirect(url_for('meetings.detail', reunion_id=reunion_id))
    
    if request.method == 'POST':
        participant_ids = request.form.getlist('participants')
        
        for user_id in participant_ids:
            # Vérifier si déjà invité
            existe = ParticipationReunion.query.filter_by(
                reunion_id=reunion_id,
                utilisateur_id=user_id
            ).first()
            
            if not existe:
                participation = ParticipationReunion(
                    reunion_id=reunion_id,
                    utilisateur_id=user_id,
                    statut='invite',
                    role='participant'
                )
                db.session.add(participation)
        
        db.session.commit()
        flash(f'{len(participant_ids)} participant(s) invité(s) avec succès !', 'success')
        return redirect(url_for('meetings.detail', reunion_id=reunion_id))
    
    # Liste des membres pouvant être invités
    deja_invites = [p.utilisateur_id for p in reunion.participants]
    membres_disponibles = User.query\
        .filter(User.statut == 'actif')\
        .filter(~User.id.in_(deja_invites))\
        .order_by(User.nom, User.prenom)\
        .all()
    
    return render_template('meetings/invite.html',
                         reunion=reunion,
                         membres_disponibles=membres_disponibles)


@bp.route('/<int:reunion_id>/respond', methods=['POST'])
@login_required
def respond(reunion_id):
    """Répondre à une invitation"""
    reunion = Reunion.query.get_or_404(reunion_id)
    reponse = request.form.get('reponse')  # confirme/refuse
    
    # Trouver la participation
    participation = ParticipationReunion.query.filter_by(
        reunion_id=reunion_id,
        utilisateur_id=current_user.id
    ).first()
    
    if not participation:
        flash('Vous n\'êtes pas invité à cette réunion.', 'danger')
        return redirect(url_for('meetings.index'))
    
    participation.statut = reponse
    participation.date_reponse = datetime.utcnow()
    db.session.commit()
    
    message = 'Participation confirmée !' if reponse == 'confirme' else 'Participation refusée.'
    flash(message, 'success')
    
    return redirect(url_for('meetings.detail', reunion_id=reunion_id))


@bp.route('/<int:reunion_id>/update_status', methods=['POST'])
@login_required
def update_status(reunion_id):
    """Mettre à jour le statut de la réunion"""
    reunion = Reunion.query.get_or_404(reunion_id)
    
    # Vérifier les permissions
    if reunion.createur_id != current_user.id and current_user.role not in ['admin', 'bec']:
        flash('Permission refusée.', 'danger')
        return redirect(url_for('meetings.detail', reunion_id=reunion_id))
    
    nouveau_statut = request.form.get('statut')
    reunion.statut = nouveau_statut
    
    # Si la réunion est terminée, permettre d'ajouter le compte rendu
    if nouveau_statut == 'terminee':
        compte_rendu = request.form.get('compte_rendu')
        if compte_rendu:
            reunion.compte_rendu = compte_rendu
    
    db.session.commit()
    flash('Statut mis à jour avec succès !', 'success')
    
    return redirect(url_for('meetings.detail', reunion_id=reunion_id))


@bp.route('/<int:reunion_id>/delete', methods=['POST'])
@login_required
def delete(reunion_id):
    """Supprimer une réunion"""
    reunion = Reunion.query.get_or_404(reunion_id)
    
    # Vérifier les permissions
    if reunion.createur_id != current_user.id and current_user.role != 'admin':
        flash('Permission refusée.', 'danger')
        return redirect(url_for('meetings.detail', reunion_id=reunion_id))
    
    db.session.delete(reunion)
    db.session.commit()
    
    flash('Réunion supprimée avec succès.', 'success')
    return redirect(url_for('meetings.index'))