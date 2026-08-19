from datetime import datetime

from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import Blueprint, jsonify, request

from config import db
from utils import _delete_doc, _get_doc, _list_collection, _refresh_completed_orders, validate_order

bp = Blueprint('orders', __name__)


@bp.route('/api/orders', methods=['GET'])
def orders_list():
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    _refresh_completed_orders()
    status = request.args.get('status')
    query = {}
    if status in {'pending', 'confirmed', 'completed', 'cancelled'}:
        query['status'] = status
    docs = list(db['orders'].find(query).sort('created_at', -1))
    return jsonify([{'_id': str(d.get('_id')), **{k: v for k, v in d.items() if k != '_id'}} for d in docs])


@bp.route('/api/orders/stats', methods=['GET'])
def orders_stats():
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    _refresh_completed_orders()
    pipeline = [{'$group': {'_id': '$status', 'count': {'$sum': 1}}}]
    buckets = {'pending': 0, 'confirmed': 0, 'completed': 0, 'cancelled': 0}
    for item in db['orders'].aggregate(pipeline):
        if item.get('_id') in buckets:
            buckets[item['_id']] = item['count']
    return jsonify({
        'pending': buckets['pending'],
        'confirmed': buckets['confirmed'],
        'completed': buckets['completed'],
        'cancelled': buckets['cancelled'],
        'total': sum(buckets.values())
    })


@bp.route('/api/orders', methods=['POST'])
def orders_create():
    data = request.get_json() or {}
    errors, clean = validate_order(data)
    if errors:
        return jsonify({'errors': errors}), 400
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    clean['customer_note'] = data.get('notes', '')
    result = db['orders'].insert_one(clean)
    created = db['orders'].find_one({'_id': result.inserted_id})
    return jsonify({
        'order_id': created['order_id'],
        '_id': str(created['_id']),
        'status': created['status'],
        'total': created['total'],
    }), 201


@bp.route('/api/orders/track', methods=['GET'])
def orders_track():
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    _refresh_completed_orders()
    order_id = (request.args.get('order_id') or '').strip()
    phone = (request.args.get('phone') or '').strip()
    if not order_id or not phone:
        return jsonify({'error': 'order_id and phone are required'}), 400
    order = db['orders'].find_one({'order_id': order_id, 'phone': phone})
    if not order:
        return jsonify({'error': 'order not found'}), 404
    return jsonify({**{k: (str(v) if k == '_id' else v) for k, v in order.items()}})


@bp.route('/api/orders/<id_>', methods=['GET'])
def orders_get(id_):
    return _get_doc('orders', id_)


@bp.route('/api/orders/<id_>/status', methods=['PATCH'])
def orders_update_status(id_):
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    data = request.get_json() or {}
    status = (data.get('status') or '').strip().lower()
    if status not in {'pending', 'confirmed', 'completed', 'cancelled'}:
        return jsonify({'error': 'status must be pending, confirmed, completed, or cancelled'}), 400

    try:
        order = db['orders'].find_one({'_id': ObjectId(id_)})
    except InvalidId:
        return jsonify({'error': 'invalid id'}), 400
    if not order:
        return jsonify({'error': 'not found'}), 404

    if order.get('status') == 'cancelled' and status in {'confirmed', 'completed'}:
        return jsonify({'error': 'cancelled orders cannot be confirmed or completed'}), 400

    update = {'status': status, 'updated_at': datetime.utcnow()}
    if status == 'cancelled':
        update['customer_note'] = data.get('reason') or order.get('customer_note') or 'Order cancelled by admin.'

    try:
        res = db['orders'].update_one({'_id': ObjectId(id_)}, {'$set': update})
    except InvalidId:
        return jsonify({'error': 'invalid id'}), 400
    if res.matched_count == 0:
        return jsonify({'error': 'not found'}), 404
    return jsonify({'status': status})


@bp.route('/api/orders/<id_>/cancel', methods=['PATCH'])
def orders_cancel(id_):
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    data = request.get_json() or {}
    reason = (data.get('reason') or '').strip()
    if not reason:
        return jsonify({'error': 'cancel reason is required'}), 400

    try:
        order = db['orders'].find_one({'_id': ObjectId(id_)})
    except InvalidId:
        return jsonify({'error': 'invalid id'}), 400
    if not order:
        return jsonify({'error': 'not found'}), 404
    if order.get('status') == 'cancelled':
        return jsonify({'error': 'order is already cancelled'}), 400

    try:
        res = db['orders'].update_one(
            {'_id': ObjectId(id_)},
            {'$set': {'status': 'cancelled', 'customer_note': reason, 'updated_at': datetime.utcnow()}}
        )
    except InvalidId:
        return jsonify({'error': 'invalid id'}), 400
    if res.matched_count == 0:
        return jsonify({'error': 'not found'}), 404
    return jsonify({'status': 'cancelled', 'reason': reason})


@bp.route('/api/orders/<id_>', methods=['DELETE'])
def orders_delete(id_):
    return _delete_doc('orders', id_)
