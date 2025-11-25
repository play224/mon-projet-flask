from flask import Blueprint, render_template
from flask_login import login_required

bp = Blueprint('gallery', __name__, url_prefix='/gallery')

@bp.route('/')
@login_required
def index():
    """Page de la galerie photo/vidéo"""
    return render_template('gallery/index.html')