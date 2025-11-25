from flask import Blueprint, render_template
from flask_login import login_required

bp = Blueprint('finances', __name__, url_prefix='/finances')

@bp.route('/')
@login_required
def index():
    """Page des cotisations et finances"""
    return render_template('finances/index.html')