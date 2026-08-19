import os

from flask import Blueprint, jsonify, request, send_from_directory

from config import ADMIN_PASS, ADMIN_USER, BASE_DIR

bp = Blueprint('admin', __name__)


@bp.route('/admin')
@bp.route('/admin/')
def admin_index():
    admin_dir = os.path.join(BASE_DIR, 'admin')
    return send_from_directory(admin_dir, 'index.html')


@bp.route('/api/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json() or {}
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()

    if not ADMIN_USER or not ADMIN_PASS:
        return jsonify({'error': 'admin credentials not configured'}), 500

    if username == ADMIN_USER and password == ADMIN_PASS:
        return jsonify({'ok': True, 'username': username})
    return jsonify({'error': 'invalid credentials'}), 401


@bp.route('/admin/static/<path:filename>')
def admin_static(filename):
    static_dir = os.path.join(BASE_DIR, 'admin', 'static')
    return send_from_directory(static_dir, filename)
