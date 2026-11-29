import os
import certifi

from pymongo import AsyncMongoClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL")
DATABASE_NAME = os.getenv("DATABASE_NAME")

client = AsyncMongoClient(
    MONGODB_URL,
    tls=True,
    tlsCAFile=certifi.where()
)

db = client[DATABASE_NAME]

urls_collection = db["urls"]