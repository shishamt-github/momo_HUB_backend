from flask import Blueprint, jsonify, request

from utils import _create_doc, _delete_doc, _get_doc, _list_collection, _update_doc, validate_menu

bp = Blueprint('menu', __name__)


@bp.route('/api/menu', methods=['GET'])
def menu_list():
    return _list_collection('menu')


@bp.route('/api/menu', methods=['POST'])
def menu_create():
    data = request.get_json() or {}
    errors, clean = validate_menu(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return _create_doc('menu', clean)


@bp.route('/api/menu/<id_>', methods=['GET'])
def menu_get(id_):
    return _get_doc('menu', id_)


@bp.route('/api/menu/<id_>', methods=['PUT'])
def menu_update(id_):
    data = request.get_json() or {}
    errors, clean = validate_menu(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return _update_doc('menu', id_, clean)


@bp.route('/api/menu/<id_>', methods=['DELETE'])
def menu_delete(id_):
    return _delete_doc('menu', id_)
