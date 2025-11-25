import os
from app import create_app, db
from app.models import (User, Filiere, Ville, Bureau, Poste, MembreBureau,
                        Cours, RessourceCours, Discussion, ProjetActivite,
                        Participation, Album, Media, ReactionMedia, CommentaireMedia,
                        TypeCotisation, Transaction, Recu, CampagneDon, BudgetAnnuel,
                        Reunion, ParticipationReunion, DocumentReunion)

# Créer l'application
app = create_app(os.getenv('FLASK_ENV') or 'default')


@app.shell_context_processor
def make_shell_context():
    """Rendre les modèles disponibles dans le shell Flask"""
    return {
        'db': db,
        'User': User,
        'Filiere': Filiere,
        'Ville': Ville,
        'Bureau': Bureau,
        'Poste': Poste,
        'MembreBureau': MembreBureau,
        'Cours': Cours,
        'RessourceCours': RessourceCours,
        'Discussion': Discussion,
        'ProjetActivite': ProjetActivite,
        'Participation': Participation,
        'Album': Album,
        'Media': Media,
        'ReactionMedia': ReactionMedia,
        'CommentaireMedia': CommentaireMedia,
        'TypeCotisation': TypeCotisation,
        'Transaction': Transaction,
        'Recu': Recu,
        'CampagneDon': CampagneDon,
        'BudgetAnnuel': BudgetAnnuel,
        'Reunion': Reunion,
        'ParticipationReunion': ParticipationReunion,
        'DocumentReunion': DocumentReunion
    }


@app.cli.command()
def init_db():
    """Initialiser la base de données avec les données de base"""
    from datetime import date
    
    print("🚀 Création de la base de données...")
    db.create_all()
    
    # Ajouter les filières
    print("📚 Ajout des filières...")
    filieres_data = [
        {'nom': 'Médecine', 'code': 'MED', 'couleur': '#e74c3c'},
        {'nom': 'MIP/MI', 'code': 'MIP', 'couleur': '#3498db'},
        {'nom': 'Architecture', 'code': 'ARCH', 'couleur': '#9b59b6'},
        {'nom': 'BCG', 'code': 'BCG', 'couleur': '#1abc9c'},
        {'nom': 'Génie civil', 'code': 'GC', 'couleur': '#f39c12'},
        {'nom': 'Génie industrielle', 'code': 'GI', 'couleur': '#34495e'},
        {'nom': 'Droit', 'code': 'DRT', 'couleur': '#d35400'},
        {'nom': 'Commerce et Gestion', 'code': 'COM', 'couleur': '#16a085'}
    ]
    
    for f_data in filieres_data:
        if not Filiere.query.filter_by(code=f_data['code']).first():
            filiere = Filiere(**f_data)
            db.session.add(filiere)
    
    # Ajouter les villes
    print("🏙️ Ajout des villes...")
    villes_noms = [
        'Casablanca', 'Rabat', 'Marrakech', 'Kénitra', 'Fès',
        'Oujda', 'Tanger', 'Tétouan', 'Agadir', 'Meknès',
        'Béni Mellal', 'El Jadida', 'Settat'
    ]
    
    for ville_nom in villes_noms:
        if not Ville.query.filter_by(nom=ville_nom).first():
            ville = Ville(nom=ville_nom)
            db.session.add(ville)
    
    db.session.commit()
    
    # Créer le Bureau Exécutif Central (BEC)
    print("🏢 Création du BEC...")
    if not Bureau.query.filter_by(type='central').first():
        bec = Bureau(
            type='central',
            nom='Bureau Exécutif Central (BEC)',
            email='bec@aseguim.org',
            actif=True
        )
        db.session.add(bec)
        db.session.commit()
    
    # Ajouter les postes BEC
    print("📋 Ajout des postes BEC...")
    postes_bec_data = [
        {'titre': 'Président(e)', 'niveau': 'central', 'ordre': 1},
        {'titre': 'Vice-Président(e)', 'niveau': 'central', 'ordre': 2},
        {'titre': 'Secrétaire Général(e)', 'niveau': 'central', 'ordre': 3},
        {'titre': 'Secrétaire Général Adjoint(e)', 'niveau': 'central', 'ordre': 4},
        {'titre': 'Trésorier(ère)', 'niveau': 'central', 'ordre': 5},
        {'titre': 'Trésorier(ère) Adjoint(e)', 'niveau': 'central', 'ordre': 6},
        {'titre': 'Commissaire aux Comptes', 'niveau': 'central', 'ordre': 7},
        {'titre': 'Chargé(e) de Communication', 'niveau': 'central', 'ordre': 8},
        {'titre': 'Chargé(e) des Affaires Académiques', 'niveau': 'central', 'ordre': 9},
        {'titre': 'Chargé(e) des Affaires Sociales et Culturelles', 'niveau': 'central', 'ordre': 10}
    ]
    
    for p_data in postes_bec_data:
        if not Poste.query.filter_by(titre=p_data['titre'], niveau='central').first():
            poste = Poste(**p_data)
            db.session.add(poste)
    
    # Ajouter les postes BER
    print("📋 Ajout des postes BER...")
    postes_ber_data = [
        {'titre': 'Coordinateur(trice) Régional(e)', 'niveau': 'regional', 'ordre': 1},
        {'titre': 'Secrétaire Régional(e)', 'niveau': 'regional', 'ordre': 2},
        {'titre': 'Trésorier(ère) Régional(e)', 'niveau': 'regional', 'ordre': 3},
        {'titre': 'Chargé(e) de Communication Régional(e)', 'niveau': 'regional', 'ordre': 4},
        {'titre': 'Chargé(e) des Affaires Académiques Régional(e)', 'niveau': 'regional', 'ordre': 5}
    ]
    
    for p_data in postes_ber_data:
        if not Poste.query.filter_by(titre=p_data['titre'], niveau='regional').first():
            poste = Poste(**p_data)
            db.session.add(poste)
    
    # Créer les types de cotisations (MONTANTS CORRIGÉS EN MAD)
    print("💰 Création des types de cotisations...")
    annee_actuelle = "2024-2025"
    
    cotisations_data = [
        {
            'nom': 'Cotisation Annuelle ASEGUIM',
            'niveau': 'general',
            'montant_minimum': 100,
            'montant_suggere': 150,
            'obligatoire': True,
            'description': 'Cotisation annuelle pour tous les membres d\'ASEGUIM (minimum 100 MAD)',
            'annee_academique': annee_actuelle
        },
        {
            'nom': 'Don volontaire',
            'niveau': 'don',
            'montant_minimum': 50,
            'montant_suggere': 0,
            'obligatoire': False,
            'description': 'Don volontaire pour soutenir les activités d\'ASEGUIM',
            'annee_academique': annee_actuelle
        },
        {
            'nom': 'Contribution aux activités',
            'niveau': 'activite',
            'montant_minimum': 100,
            'montant_suggere': 200,
            'obligatoire': False,
            'description': 'Contribution pour financer les activités et événements',
            'annee_academique': annee_actuelle
        }
    ]
    
    for c_data in cotisations_data:
        if not TypeCotisation.query.filter_by(nom=c_data['nom'], annee_academique=annee_actuelle).first():
            cotisation = TypeCotisation(**c_data)
            db.session.add(cotisation)
    
    # Créer un utilisateur admin par défaut
    print("👤 Création de l'utilisateur admin...")
    if not User.query.filter_by(email='admin@aseguim.org').first():
        admin = User(
            email='admin@aseguim.org',
            prenom='Admin',
            nom='ASEGUIM',
            role='admin',
            statut='actif'
        )
        admin.set_password('admin123')
        db.session.add(admin)
    
    db.session.commit()
    
    print("\n✅ Base de données initialisée avec succès!")
    print("\n📝 Informations de connexion par défaut:")
    print("   Email: admin@aseguim.org")
    print("   Mot de passe: admin123")
    print("\n💰 Cotisations configurées:")
    print("   - Cotisation annuelle: 100 MAD minimum (150 MAD suggéré)")
    print("   - Don volontaire: à partir de 50 MAD")
    print("\n⚠️  IMPORTANT: Changez le mot de passe admin dès votre première connexion!")


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)