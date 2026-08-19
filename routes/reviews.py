from flask import Blueprint, jsonify, request

from utils import _create_doc, _delete_doc, _get_doc, _list_collection, _update_doc, validate_review

bp = Blueprint('reviews', __name__)


@bp.route('/api/reviews', methods=['GET'])
def reviews_list():
    return _list_collection('reviews')


@bp.route('/api/reviews', methods=['POST'])
def reviews_create():
    data = request.get_json() or {}
    errors, clean = validate_review(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return _create_doc('reviews', clean)


@bp.route('/api/reviews/<id_>', methods=['GET'])
def reviews_get(id_):
    return _get_doc('reviews', id_)


@bp.route('/api/reviews/<id_>', methods=['PUT'])
def reviews_update(id_):
    data = request.get_json() or {}
    errors, clean = validate_review(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return _update_doc('reviews', id_, clean)


@bp.route('/api/reviews/<id_>', methods=['DELETE'])
def reviews_delete(id_):
    return _delete_doc('reviews', id_)
