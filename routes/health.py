from flask import Blueprint, jsonify

from config import db

bp = Blueprint('health', __name__)


@bp.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'db_connected': db is not None})
