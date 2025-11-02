import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import Settings


async def main():
    s = Settings()
    client = AsyncIOMotorClient(s.MONGO_URI)
    db = client[s.MONGO_DB]

    await db["users"].create_index("email", unique=True)
    await db["jobs"].create_index([("companyId", 1), ("status", 1), ("createdAt", -1)])
    await db["jobs"].create_index("skills")
    await db["applications"].create_index([("founderId", 1), ("appliedAt", -1)])

    client.close()

if __name__ == "__main__":
    asyncio.run(main())
