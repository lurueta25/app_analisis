import os

import certifi
from dotenv import load_dotenv

load_dotenv()


class Config:
    MONGO_URI = os.environ["MONGO_URI"]
    DB_NAME = os.environ.get("DB_NAME", "netflix_db")
    COLLECTION_NAME = os.environ.get("COLLECTION_NAME", "titles")
    TLS_CA_FILE = certifi.where()
