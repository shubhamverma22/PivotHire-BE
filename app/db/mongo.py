from motor.motor_asyncio import AsyncIOMotorClient
from fastapi import FastAPI, Request
from app.config import settings

client: AsyncIOMotorClient | None = None

async def connect_to_mongo(app: FastAPI):
    global client
    client = AsyncIOMotorClient(settings.MONGO_URI, uuidRepresentation="standard")
    app.state.db = client[settings.MONGO_DB]

async def close_mongo_connection(app: FastAPI):
    if client:
        client.close()

async def get_db(request: Request):
    return request.app.state.db
