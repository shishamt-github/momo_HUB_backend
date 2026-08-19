import logging
import os

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError

BASE_DIR = os.path.dirname(__file__)
load_dotenv(dotenv_path=os.path.join(BASE_DIR, '.env'))

ADMIN_USER = os.getenv('ADMIN_USER', '').strip()
ADMIN_PASS = os.getenv('ADMIN_PASS', '').strip()
MONGOURL = os.getenv('MONGOURL', '').strip()

client = None
db = None

if MONGOURL:
    logging.basicConfig(level=logging.INFO)
    try:
        client = MongoClient(MONGOURL, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        db = client.get_default_database()
        if db is None:
            db = client['appdb']
        logging.info('MongoDB connected and authenticated')
    except PyMongoError as exc:
        logging.warning('MongoDB connection failed: %s', exc)
        client = None
        db = None
