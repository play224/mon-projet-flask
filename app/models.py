from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ==================== MODÈLES PRINCIPAUX ====================

class User(UserMixin, db.Model):
    """Modèle Utilisateur - Tous les membres d'ASEGUIM"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # Informations personnelles
    prenom = db.Column(db.String(50), nullable=False)
    nom = db.Column(db.String(50), nullable=False)
    telephone = db.Column(db.String(20))
    photo_profil = db.Column(db.String(255), default='default.jpg')
    date_naissance = db.Column(db.Date)
    genre = db.Column(db.String(10))
    
    # Informations académiques
    filiere_id = db.Column(db.Integer, db.ForeignKey('filieres.id'))
    annee_etude = db.Column(db.Integer)
    etablissement = db.Column(db.String(200))
    
    # Localisation
    ville_id = db.Column(db.Integer, db.ForeignKey('villes.id'))
    adresse = db.Column(db.String(255))
    
    # Statut et dates
    statut = db.Column(db.String(20), default='actif')
    date_inscription = db.Column(db.DateTime, default=datetime.utcnow)
    derniere_connexion = db.Column(db.DateTime)
    
    # Rôle
    role = db.Column(db.String(20), default='etudiant')
    
    # Relations
    filiere = db.relationship('Filiere', backref='etudiants')
    ville = db.relationship('Ville', backref='residents')
    postes_bureau = db.relationship('MembreBureau', back_populates='membre', cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', foreign_keys='Transaction.utilisateur_id', back_populates='utilisateur', cascade='all, delete-orphan')
    medias_uploades = db.relationship('Media', back_populates='uploadeur', foreign_keys='Media.uploade_par')
    participations = db.relationship('Participation', back_populates='utilisateur', cascade='all, delete-orphan')
    reunions_creees = db.relationship('Reunion', back_populates='createur', foreign_keys='Reunion.createur_id')
    participations_reunions = db.relationship('ParticipationReunion', back_populates='participant', cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"
    
    @property
    def est_membre_bureau(self):
        return any(mb.est_actif for mb in self.postes_bureau)
    
    @property
    def poste_actuel(self):
        for mb in self.postes_bureau:
            if mb.est_actif:
                return mb
        return None
    
    def __repr__(self):
        return f'<User {self.nom_complet}>'


class Filiere(db.Model):
    """Filières d'études"""
    __tablename__ = 'filieres'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), unique=True, nullable=False)
    code = db.Column(db.String(10), unique=True)
    description = db.Column(db.Text)
    couleur = db.Column(db.String(7), default='#3498db')
    
    cours = db.relationship('Cours', back_populates='filiere', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Filiere {self.nom}>'


class Ville(db.Model):
    """Villes/Régions du Maroc"""
    __tablename__ = 'villes'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), unique=True, nullable=False)
    code_postal = db.Column(db.String(10))
    pays = db.Column(db.String(50), default='Maroc')
    
    bureaux = db.relationship('Bureau', back_populates='ville', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Ville {self.nom}>'


# ==================== GESTION DES BUREAUX ====================

class Bureau(db.Model):
    """Bureaux Exécutifs (Central et Régionaux)"""
    __tablename__ = 'bureaux'
    
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(20), nullable=False)
    nom = db.Column(db.String(100), nullable=False)
    
    ville_id = db.Column(db.Integer, db.ForeignKey('villes.id'))
    
    email = db.Column(db.String(120))
    telephone = db.Column(db.String(20))
    adresse = db.Column(db.String(255))
    
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    actif = db.Column(db.Boolean, default=True)
    
    ville = db.relationship('Ville', back_populates='bureaux')
    membres = db.relationship('MembreBureau', back_populates='bureau', cascade='all, delete-orphan')
    activites = db.relationship('ProjetActivite', back_populates='organisateur', cascade='all, delete-orphan')
    budgets = db.relationship('BudgetAnnuel', back_populates='bureau', cascade='all, delete-orphan')
    reunions = db.relationship('Reunion', back_populates='bureau_organisateur', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Bureau {self.nom}>'


class Poste(db.Model):
    """Postes dans les bureaux"""
    __tablename__ = 'postes'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(100), nullable=False)
    niveau = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text)
    ordre = db.Column(db.Integer, default=0)
    
    attributions = db.relationship('MembreBureau', back_populates='poste', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Poste {self.titre}>'


class MembreBureau(db.Model):
    """Association entre Utilisateurs et Postes dans un Bureau"""
    __tablename__ = 'membres_bureau'
    
    id = db.Column(db.Integer, primary_key=True)
    
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    bureau_id = db.Column(db.Integer, db.ForeignKey('bureaux.id'), nullable=False)
    poste_id = db.Column(db.Integer, db.ForeignKey('postes.id'), nullable=False)
    
    date_debut = db.Column(db.Date, nullable=False)
    date_fin = db.Column(db.Date)
    
    membre = db.relationship('User', back_populates='postes_bureau')
    bureau = db.relationship('Bureau', back_populates='membres')
    poste = db.relationship('Poste', back_populates='attributions')
    
    @property
    def est_actif(self):
        if self.date_fin is None:
            return True
        return self.date_fin >= datetime.now().date()
    
    def __repr__(self):
        return f'<MembreBureau {self.membre.nom_complet} - {self.poste.titre}>'


# ==================== RÉUNIONS & APPELS ====================

class Reunion(db.Model):
    """Réunions et appels (audio/vidéo)"""
    __tablename__ = 'reunions'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    type = db.Column(db.String(20), nullable=False)
    
    bureau_id = db.Column(db.Integer, db.ForeignKey('bureaux.id'))
    createur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    date_heure = db.Column(db.DateTime, nullable=False)
    duree_estimee = db.Column(db.Integer)
    lieu = db.Column(db.String(200))
    lien_reunion = db.Column(db.String(500))
    plateforme = db.Column(db.String(50))
    
    statut = db.Column(db.String(20), default='programmee')
    ordre_du_jour = db.Column(db.Text)
    compte_rendu = db.Column(db.Text)
    
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    rappel_envoye = db.Column(db.Boolean, default=False)
    enregistrement_url = db.Column(db.String(500))
    
    bureau_organisateur = db.relationship('Bureau', back_populates='reunions')
    createur = db.relationship('User', back_populates='reunions_creees', foreign_keys=[createur_id])
    participants = db.relationship('ParticipationReunion', back_populates='reunion', cascade='all, delete-orphan')
    documents = db.relationship('DocumentReunion', back_populates='reunion', cascade='all, delete-orphan')
    
    @property
    def participants_confirmes(self):
        return [p for p in self.participants if p.statut == 'confirme']
    
    @property
    def nombre_participants(self):
        return len(self.participants_confirmes)
    
    def __repr__(self):
        return f'<Reunion {self.titre}>'


class ParticipationReunion(db.Model):
    """Participation aux réunions"""
    __tablename__ = 'participations_reunions'
    
    id = db.Column(db.Integer, primary_key=True)
    reunion_id = db.Column(db.Integer, db.ForeignKey('reunions.id'), nullable=False)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    statut = db.Column(db.String(20), default='invite')
    role = db.Column(db.String(30))
    date_reponse = db.Column(db.DateTime)
    commentaire = db.Column(db.Text)
    
    date_invitation = db.Column(db.DateTime, default=datetime.utcnow)
    notification_envoyee = db.Column(db.Boolean, default=False)
    
    reunion = db.relationship('Reunion', back_populates='participants')
    participant = db.relationship('User', back_populates='participations_reunions')
    
    def __repr__(self):
        return f'<ParticipationReunion {self.participant.nom_complet} - {self.reunion.titre}>'


class DocumentReunion(db.Model):
    """Documents liés aux réunions"""
    __tablename__ = 'documents_reunions'
    
    id = db.Column(db.Integer, primary_key=True)
    reunion_id = db.Column(db.Integer, db.ForeignKey('reunions.id'), nullable=False)
    
    titre = db.Column(db.String(200), nullable=False)
    type = db.Column(db.String(30))
    fichier_url = db.Column(db.String(500), nullable=False)
    taille_fichier = db.Column(db.Integer)
    
    ajoute_par_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    
    reunion = db.relationship('Reunion', back_populates='documents')
    ajoute_par = db.relationship('User', foreign_keys=[ajoute_par_id])
    
    def __repr__(self):
        return f'<DocumentReunion {self.titre}>'


# ==================== COURS & COLLABORATION ====================

class Cours(db.Model):
    """Cours et matières"""
    __tablename__ = 'cours'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    code = db.Column(db.String(20))
    
    filiere_id = db.Column(db.Integer, db.ForeignKey('filieres.id'), nullable=False)
    createur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    statut = db.Column(db.String(20), default='actif')
    niveau = db.Column(db.String(50))
    
    filiere = db.relationship('Filiere', back_populates='cours')
    createur = db.relationship('User', foreign_keys=[createur_id])
    ressources = db.relationship('RessourceCours', back_populates='cours', cascade='all, delete-orphan')
    discussions = db.relationship('Discussion', back_populates='cours', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Cours {self.titre}>'


class RessourceCours(db.Model):
    """Ressources pédagogiques"""
    __tablename__ = 'ressources_cours'
    
    id = db.Column(db.Integer, primary_key=True)
    cours_id = db.Column(db.Integer, db.ForeignKey('cours.id'), nullable=False)
    
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    type = db.Column(db.String(20), nullable=False)
    fichier_url = db.Column(db.String(500))
    taille_fichier = db.Column(db.Integer)
    
    ajoutee_par_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    telechargements = db.Column(db.Integer, default=0)
    
    cours = db.relationship('Cours', back_populates='ressources')
    ajoutee_par = db.relationship('User', foreign_keys=[ajoutee_par_id])
    
    def __repr__(self):
        return f'<RessourceCours {self.titre}>'


class Discussion(db.Model):
    """Forum de discussion"""
    __tablename__ = 'discussions'
    
    id = db.Column(db.Integer, primary_key=True)
    cours_id = db.Column(db.Integer, db.ForeignKey('cours.id'))
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    message = db.Column(db.Text, nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('discussions.id'))
    
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    modifie = db.Column(db.Boolean, default=False)
    
    cours = db.relationship('Cours', back_populates='discussions')
    auteur = db.relationship('User', foreign_keys=[utilisateur_id])
    reponses = db.relationship('Discussion', backref=db.backref('parent', remote_side=[id]))
    
    def __repr__(self):
        return f'<Discussion par {self.auteur.nom_complet}>'


# ==================== PROJETS & ACTIVITÉS ====================

class ProjetActivite(db.Model):
    """Projets et Activités"""
    __tablename__ = 'projets_activites'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    type = db.Column(db.String(20), nullable=False)
    
    organisateur_id = db.Column(db.Integer, db.ForeignKey('bureaux.id'), nullable=False)
    createur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    date_debut = db.Column(db.DateTime, nullable=False)
    date_fin = db.Column(db.DateTime)
    lieu = db.Column(db.String(200))
    
    statut = db.Column(db.String(20), default='planifie')
    visibilite = db.Column(db.String(20), default='public')
    
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    image_couverture = db.Column(db.String(255))
    nombre_places = db.Column(db.Integer)
    
    organisateur = db.relationship('Bureau', back_populates='activites')
    createur = db.relationship('User', foreign_keys=[createur_id])
    participations = db.relationship('Participation', back_populates='activite', cascade='all, delete-orphan')
    albums = db.relationship('Album', back_populates='activite', cascade='all, delete-orphan')
    
    @property
    def participants_confirmes(self):
        return [p for p in self.participations if p.statut == 'confirme']
    
    @property
    def nombre_participants(self):
        return len(self.participants_confirmes)
    
    def __repr__(self):
        return f'<ProjetActivite {self.titre}>'


class Participation(db.Model):
    """Participation aux activités"""
    __tablename__ = 'participations'
    
    id = db.Column(db.Integer, primary_key=True)
    activite_id = db.Column(db.Integer, db.ForeignKey('projets_activites.id'), nullable=False)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    statut = db.Column(db.String(20), default='invite')
    date_reponse = db.Column(db.DateTime)
    commentaire = db.Column(db.Text)
    
    date_invitation = db.Column(db.DateTime, default=datetime.utcnow)
    
    activite = db.relationship('ProjetActivite', back_populates='participations')
    utilisateur = db.relationship('User', back_populates='participations')
    
    def __repr__(self):
        return f'<Participation {self.utilisateur.nom_complet} - {self.activite.titre}>'


# ==================== GALERIE MÉDIA ====================

class Album(db.Model):
    """Albums photos/vidéos"""
    __tablename__ = 'albums'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    activite_id = db.Column(db.Integer, db.ForeignKey('projets_activites.id'))
    createur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    image_couverture = db.Column(db.String(255))
    visibilite = db.Column(db.String(20), default='public')
    
    activite = db.relationship('ProjetActivite', back_populates='albums')
    createur = db.relationship('User', foreign_keys=[createur_id])
    medias = db.relationship('Media', back_populates='album', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Album {self.titre}>'


class Media(db.Model):
    """Photos et Vidéos"""
    __tablename__ = 'medias'
    
    id = db.Column(db.Integer, primary_key=True)
    album_id = db.Column(db.Integer, db.ForeignKey('albums.id'), nullable=False)
    
    type = db.Column(db.String(20), nullable=False)
    titre = db.Column(db.String(200))
    description = db.Column(db.Text)
    
    fichier_url = db.Column(db.String(500), nullable=False)
    miniature_url = db.Column(db.String(500))
    taille_fichier = db.Column(db.Integer)
    
    uploade_par = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date_upload = db.Column(db.DateTime, default=datetime.utcnow)
    likes_count = db.Column(db.Integer, default=0)
    
    album = db.relationship('Album', back_populates='medias')
    uploadeur = db.relationship('User', back_populates='medias_uploades', foreign_keys=[uploade_par])
    reactions = db.relationship('ReactionMedia', back_populates='media', cascade='all, delete-orphan')
    commentaires = db.relationship('CommentaireMedia', back_populates='media', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Media {self.titre or "Sans titre"}>'


class ReactionMedia(db.Model):
    """Réactions sur les médias"""
    __tablename__ = 'reactions_medias'
    
    id = db.Column(db.Integer, primary_key=True)
    media_id = db.Column(db.Integer, db.ForeignKey('medias.id'), nullable=False)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    type_reaction = db.Column(db.String(20), default='like')
    date_reaction = db.Column(db.DateTime, default=datetime.utcnow)
    
    media = db.relationship('Media', back_populates='reactions')
    utilisateur = db.relationship('User')
    
    __table_args__ = (db.UniqueConstraint('media_id', 'utilisateur_id', name='unique_reaction'),)


class CommentaireMedia(db.Model):
    """Commentaires sur les médias"""
    __tablename__ = 'commentaires_medias'
    
    id = db.Column(db.Integer, primary_key=True)
    media_id = db.Column(db.Integer, db.ForeignKey('medias.id'), nullable=False)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    commentaire = db.Column(db.Text, nullable=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    media = db.relationship('Media', back_populates='commentaires')
    auteur = db.relationship('User')


# ==================== FINANCES ====================

class TypeCotisation(db.Model):
    """Types de cotisations et dons"""
    __tablename__ = 'types_cotisation'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    niveau = db.Column(db.String(20), nullable=False)
    montant_minimum = db.Column(db.Float, nullable=False)
    montant_suggere = db.Column(db.Float)
    obligatoire = db.Column(db.Boolean, default=True)
    description = db.Column(db.Text)
    annee_academique = db.Column(db.String(20))
    
    transactions = db.relationship('Transaction', back_populates='type_cotisation', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<TypeCotisation {self.nom}>'


class Transaction(db.Model):
    """Transactions financières"""
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    type_cotisation_id = db.Column(db.Integer, db.ForeignKey('types_cotisation.id'), nullable=False)
    
    montant_paye = db.Column(db.Float, nullable=False)
    methode_paiement = db.Column(db.String(50))
    reference_transaction = db.Column(db.String(100))
    
    statut = db.Column(db.String(20), default='en_attente')
    date_paiement = db.Column(db.DateTime, default=datetime.utcnow)
    valide_par_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    date_validation = db.Column(db.DateTime)
    
    recu_genere = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text)
    preuve_paiement = db.Column(db.String(255))
    
    utilisateur = db.relationship('User', foreign_keys=[utilisateur_id], back_populates='transactions')
    type_cotisation = db.relationship('TypeCotisation', back_populates='transactions')
    validateur = db.relationship('User', foreign_keys=[valide_par_id])
    recu = db.relationship('Recu', back_populates='transaction', uselist=False, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Transaction {self.utilisateur.nom_complet} - {self.montant_paye} MAD>'


class Recu(db.Model):
    """Reçus de paiement"""
    __tablename__ = 'recus'
    
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.Integer, db.ForeignKey('transactions.id'), nullable=False, unique=True)
    
    numero_recu = db.Column(db.String(50), unique=True, nullable=False)
    fichier_pdf = db.Column(db.String(255))
    date_generation = db.Column(db.DateTime, default=datetime.utcnow)
    
    transaction = db.relationship('Transaction', back_populates='recu')
    
    def __repr__(self):
        return f'<Recu {self.numero_recu}>'


class CampagneDon(db.Model):
    """Campagnes de collecte"""
    __tablename__ = 'campagnes_dons'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    objectif_montant = db.Column(db.Float, nullable=False)
    montant_collecte = db.Column(db.Float, default=0)
    
    date_debut = db.Column(db.DateTime, nullable=False)
    date_fin = db.Column(db.DateTime)
    
    image_banniere = db.Column(db.String(255))
    createur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    statut = db.Column(db.String(20), default='active')
    
    createur = db.relationship('User', foreign_keys=[createur_id])
    
    @property
    def pourcentage_atteint(self):
        if self.objectif_montant == 0:
            return 0
        return (self.montant_collecte / self.objectif_montant) * 100
    
    def __repr__(self):
        return f'<CampagneDon {self.titre}>'


class BudgetAnnuel(db.Model):
    """Budget annuel par bureau"""
    __tablename__ = 'budgets_annuels'
    
    id = db.Column(db.Integer, primary_key=True)
    bureau_id = db.Column(db.Integer, db.ForeignKey('bureaux.id'), nullable=False)
    
    annee_academique = db.Column(db.String(20), nullable=False)
    montant_prevu = db.Column(db.Float, nullable=False)
    montant_collecte = db.Column(db.Float, default=0)
    montant_depense = db.Column(db.Float, default=0)
    
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    bureau = db.relationship('Bureau', back_populates='budgets')
    
    @property
    def solde(self):
        return self.montant_collecte - self.montant_depense
    
    def __repr__(self):
        return f'<BudgetAnnuel {self.bureau.nom} - {self.annee_academique}>'