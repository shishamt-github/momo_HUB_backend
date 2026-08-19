from flask import Blueprint, jsonify, request

from utils import _create_doc, _delete_doc, _get_doc, _list_collection, _update_doc, validate_gallery

bp = Blueprint('gallery', __name__)


@bp.route('/api/gallery', methods=['GET'])
def gallery_list():
    return _list_collection('gallery')


@bp.route('/api/gallery', methods=['POST'])
def gallery_create():
    data = request.get_json() or {}
    errors, clean = validate_gallery(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return _create_doc('gallery', clean)


@bp.route('/api/gallery/<id_>', methods=['GET'])
def gallery_get(id_):
    return _get_doc('gallery', id_)


@bp.route('/api/gallery/<id_>', methods=['PUT'])
def gallery_update(id_):
    data = request.get_json() or {}
    errors, clean = validate_gallery(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return _update_doc('gallery', id_, clean)


@bp.route('/api/gallery/<id_>', methods=['DELETE'])
def gallery_delete(id_):
    return _delete_doc('gallery', id_)
