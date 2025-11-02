
USERS = "users"  # MongoDB collection name

# Create a new user document in MongoDB
async def create_user(db, email: str, password_hash: str, roles: list[str]):
    doc = {"email": email, "password_hash": password_hash, "roles": roles}
    result = await db[USERS].insert_one(doc)   # Insert document
    doc["id"] = str(result.inserted_id)        # Add ID for easy reference
    return doc

# Get a user document by email (for login/check duplicate)
async def get_user_by_email(db, email: str):
    doc = await db[USERS].find_one({"email": email})
    if doc:
        doc["id"] = str(doc["_id"])
    return doc

# Get a user document by ID (for authenticated "me" endpoint)
async def get_user_by_id(db, user_id: str):
    from bson import ObjectId
    doc = await db[USERS].find_one({"_id": ObjectId(user_id)})
    if doc:
        doc["id"] = str(doc["_id"])
    return doc
