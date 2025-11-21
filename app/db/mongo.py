# app/db/mongo.py
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

_client: Optional[AsyncIOMotorClient] = None

def get_client() -> AsyncIOMotorClient:
    """
    Singleton-style Mongo client.
    Logs when a new client is created and when an existing client is reused.
    """
    global _client
    if _client is None:
        logger.info("Creating new MongoDB client...")
        _client = AsyncIOMotorClient(settings.MONGO_URI)
        logger.info("MongoDB client initialized")
    else:
        logger.debug("Reusing existing MongoDB client")
    return _client

def get_database():
    client = get_client()
    return client[settings.MONGO_DB_NAME]
