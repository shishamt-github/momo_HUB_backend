from datetime import datetime, timedelta

from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import jsonify

from config import db


def _serialize(doc):
    if not doc:
        return None
    doc = dict(doc)
    if '_id' in doc:
        doc['_id'] = str(doc['_id'])
    return doc


def _list_collection(name):
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    docs = list(db[name].find())
    return jsonify([_serialize(d) for d in docs])


def _get_doc(name, id_):
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    try:
        obj = db[name].find_one({'_id': ObjectId(id_)})
    except InvalidId:
        return jsonify({'error': 'invalid id'}), 400
    if not obj:
        return jsonify({'error': 'not found'}), 404
    return jsonify(_serialize(obj))


def _create_doc(name, doc):
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    res = db[name].insert_one(doc)
    return jsonify({'_id': str(res.inserted_id)}), 201


def _update_doc(name, id_, update):
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    try:
        res = db[name].update_one({'_id': ObjectId(id_)}, {'$set': update})
    except InvalidId:
        return jsonify({'error': 'invalid id'}), 400
    if res.matched_count == 0:
        return jsonify({'error': 'not found'}), 404
    return jsonify({'updated': res.modified_count})


def _delete_doc(name, id_):
    if db is None:
        return jsonify({'error': 'MONGOURL not configured'}), 500
    try:
        res = db[name].delete_one({'_id': ObjectId(id_)})
    except InvalidId:
        return jsonify({'error': 'invalid id'}), 400
    if res.deleted_count == 0:
        return jsonify({'error': 'not found'}), 404
    return jsonify({'deleted': True})


def _order_datetime(order):
    order_date = (order.get('order_date') or '').strip()
    order_time = (order.get('order_time') or '').strip()
    if not order_date or not order_time:
        return None
    try:
        return datetime.strptime(f'{order_date} {order_time}', '%Y-%m-%d %H:%M')
    except ValueError:
        return None


def _refresh_completed_orders():
    if db is None:
        return
    now = datetime.utcnow()
    for order in db['orders'].find({'status': 'confirmed'}):
        scheduled = _order_datetime(order)
        if scheduled is None:
            continue
        if now >= scheduled + timedelta(minutes=30):
            db['orders'].update_one(
                {'_id': order['_id']},
                {'$set': {'status': 'completed', 'updated_at': now}}
            )


def validate_menu(data):
    errors = []
    image = data.get('image_url')
    if not image:
        errors.append('image_url is required')
    price = data.get('price')
    try:
        price = float(price)
    except Exception:
        errors.append('price is required and must be numeric')
    fire = data.get('fire_count')
    try:
        fire = int(fire)
        if not (0 <= fire <= 3):
            errors.append('fire_count must be between 0 and 3')
    except Exception:
        errors.append('fire_count is required and must be an integer 0-3')
    category = data.get('category') or ''
    if not category:
        errors.append('category is required')
    name = data.get('name')
    if not name:
        errors.append('name is required')
    desc = data.get('description') or ''
    if '\n' not in desc and len(desc.strip()) < 40:
        errors.append('description must be two lines or at least 40 characters')
    tag = data.get('tag') or None
    return errors, {
        'image_url': image,
        'price': price if isinstance(price, float) else data.get('price'),
        'tag': tag,
        'fire_count': fire if isinstance(fire, int) else data.get('fire_count'),
        'category': category,
        'name': name,
        'description': desc,
    }


def validate_gallery(data):
    image = data.get('image_url')
    if not image:
        return ['image_url is required'], {'image_url': None, 'description': data.get('description')}
    return [], {'image_url': image, 'description': data.get('description')}


def validate_review(data):
    errors = []
    stars = data.get('stars')
    try:
        stars = int(stars)
        if not (1 <= stars <= 5):
            errors.append('stars must be an integer between 1 and 5')
    except Exception:
        errors.append('stars is required and must be integer 1-5')
    details = data.get('details') or ''
    words = len(details.split())
    if words < 5 or words > 200:
        errors.append('details must be between 5 and 200 words')
    name = data.get('name') or 'Anonymous'
    designation = data.get('designation') or 'Momo Lover'
    return errors, {
        'stars': stars if isinstance(stars, int) else data.get('stars'),
        'details': details,
        'name': name,
        'designation': designation,
    }


def validate_chat_message(data):
    errors = []
    name = (data.get('name') or '').strip()
    phone = (data.get('phone') or '').strip()
    message = (data.get('message') or '').strip()

    if not name:
        errors.append('name is required')
    if not phone:
        errors.append('phone is required')
    if not message:
        errors.append('message is required')
    if len(message) > 500:
        errors.append('message must be 500 characters or less')

    return errors, {
        'name': name,
        'phone': phone,
        'message': message,
        'read': False,
        'created_at': datetime.utcnow(),
    }


def _generate_order_id():
    if db is None:
        return 'ORD-000001'
    last = db['orders'].find_one({}, sort=[('_id', -1)])
    number = 1
    if last and last.get('order_id'):
        try:
            number = int(str(last.get('order_id')).split('-')[-1]) + 1
        except (TypeError, ValueError):
            number = 1
    return f'ORD-{number:06d}'


def validate_order(data):
    errors = []
    order_type = (data.get('order_type') or '').strip().lower()
    if order_type not in {'table', 'delivery'}:
        errors.append('order_type must be either table or delivery')

    order_date = (data.get('order_date') or '').strip()
    if not order_date:
        errors.append('order_date is required')

    order_time = (data.get('order_time') or '').strip()
    if not order_time:
        errors.append('order_time is required')

    phone = (data.get('phone') or '').strip()
    if not phone:
        errors.append('phone is required')

    raw_items = data.get('items') or []
    if not isinstance(raw_items, list) or not raw_items:
        errors.append('at least one menu item is required')

    clean_items = []
    if isinstance(raw_items, list):
        for item in raw_items:
            if not isinstance(item, dict):
                continue
            name = (item.get('name') or '').strip()
            qty = int(item.get('qty', 1) or 1)
            price = float(item.get('price', 0) or 0)
            if not name:
                errors.append('each order item must include a name')
                continue
            if qty <= 0:
                errors.append('item quantity must be greater than zero')
                continue
            clean_items.append({
                'name': name,
                'qty': qty,
                'price': price,
                'category': item.get('category', '')
            })

    tip = float(data.get('tip', 0) or 0)
    subtotal = sum(float(item['qty']) * float(item['price']) for item in clean_items)
    total = subtotal + tip

    return errors, {
        'order_type': order_type,
        'order_date': order_date,
        'order_time': order_time,
        'phone': phone,
        'items': clean_items,
        'tip': tip,
        'subtotal': round(subtotal, 2),
        'total': round(total, 2),
        'status': 'pending',
        'created_at': datetime.utcnow(),
        'updated_at': datetime.utcnow(),
        'order_id': _generate_order_id(),
    }
