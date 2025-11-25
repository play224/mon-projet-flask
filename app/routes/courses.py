from flask import Blueprint, render_template
from flask_login import login_required

bp = Blueprint('courses', __name__, url_prefix='/courses')

@bp.route('/')
@login_required
def index():
    """Page des cours et ressources"""
    return render_template('courses/index.html')