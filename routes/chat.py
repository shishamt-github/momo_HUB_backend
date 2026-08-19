from flask import Blueprint, jsonify, request

from bson.errors import InvalidId
from bson.objectid import ObjectId

from config import db
from utils import _create_doc, _delete_doc, _get_doc, validate_chat_message

bp = Blueprint('chat', __name__)


@bp.route('/api/chat', methods=['GET'])
def chat_list():
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    status = request.args.get('status')
    query = {}
    if status == 'read':
        query['read'] = True
    elif status == 'unread':
        query['read'] = {'$ne': True}

    docs = list(db['chat_messages'].find(query).sort('created_at', -1))
    return jsonify([{**d, '_id': str(d.get('_id'))} for d in docs])


@bp.route('/api/chat', methods=['POST'])
def chat_create():
    data = request.get_json() or {}
    errors, clean = validate_chat_message(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return _create_doc('chat_messages', clean)


@bp.route('/api/chat/<id_>', methods=['GET'])
def chat_get(id_):
    return _get_doc('chat_messages', id_)


@bp.route('/api/chat/<id_>/read', methods=['PATCH'])
def chat_mark_read(id_):
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    try:
        res = db['chat_messages'].update_one({'_id': ObjectId(id_)}, {'$set': {'read': True}})
    except InvalidId:
        return jsonify({'error': 'invalid id'}), 400
    if res.matched_count == 0:
        return jsonify({'error': 'not found'}), 404
    return jsonify({'read': True})


@bp.route('/api/chat/<id_>', methods=['DELETE'])
def chat_delete(id_):
    return _delete_doc('chat_messages', id_)
