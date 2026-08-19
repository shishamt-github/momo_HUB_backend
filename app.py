import os

from flask import Flask

try:
    from flask_cors import CORS
except Exception:
    CORS = None

from routes import admin_bp, chat_bp, gallery_bp, health_bp, menu_bp, orders_bp, reviews_bp

app = Flask(__name__)
if CORS:
    CORS(app)

app.register_blueprint(health_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(menu_bp)
app.register_blueprint(gallery_bp)
app.register_blueprint(reviews_bp)
app.register_blueprint(chat_bp)
app.register_blueprint(admin_bp)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 5000)), debug=os.getenv('FLASK_DEBUG', '1') == '1')
