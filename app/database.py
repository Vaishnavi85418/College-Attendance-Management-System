import asyncio
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

logger = logging.getLogger("uvicorn")

class MemoryCollection:
    def __init__(self, name):
        self.name = name
        self.data = []

    def find(self, query=None, projection=None):
        query = query or {}
        results = []
        for doc in self.data:
            match = True
            for k, v in query.items():
                if isinstance(v, dict) and "$in" in v:
                    if doc.get(k) not in v["$in"]:
                        match = False
                        break
                elif isinstance(v, dict) and "$ne" in v:
                    if doc.get(k) == v["$ne"]:
                        match = False
                        break
                elif doc.get(k) != v:
                    match = False
                    break
            if match:
                results.append(dict(doc))
        return MemoryCursor(results)

    async def find_one(self, query=None):
        query = query or {}
        for doc in self.data:
            match = True
            for k, v in query.items():
                if isinstance(v, dict) and "$in" in v:
                    if doc.get(k) not in v["$in"]:
                        match = False
                        break
                elif doc.get(k) != v:
                    match = False
                    break
            if match:
                return dict(doc)
        return None

    async def insert_one(self, document):
        doc = dict(document)
        if "_id" not in doc:
            doc["_id"] = str(len(self.data) + 1)
        self.data.append(doc)
        class Result:
            inserted_id = doc["_id"]
        return Result()

    async def update_one(self, query, update):
        target = await self.find_one(query)
        if target:
            idx = next(i for i, d in enumerate(self.data) if d.get("_id") == target.get("_id") or d.get("email") == target.get("email") or d.get("student_id") == target.get("student_id") or d.get("teacher_id") == target.get("teacher_id") or d.get("subject_id") == target.get("subject_id") or d.get("lecture_id") == target.get("lecture_id") or d.get("attendance_id") == target.get("attendance_id"))
            if "$set" in update:
                self.data[idx].update(update["$set"])
            class Result:
                modified_count = 1
            return Result()
        class Result:
            modified_count = 0
        return Result()

    async def delete_one(self, query):
        target = await self.find_one(query)
        if target:
            self.data = [d for d in self.data if d != target]
            class Result:
                deleted_count = 1
            return Result()
        class Result:
            deleted_count = 0
        return Result()

    async def count_documents(self, query=None):
        cursor = self.find(query)
        items = await cursor.to_list(length=1000)
        return len(items)

class MemoryCursor:
    def __init__(self, items):
        self.items = items

    async def to_list(self, length=1000):
        return self.items[:length]

class MemoryDatabase:
    def __init__(self):
        self.collections = {}

    def __getitem__(self, name):
        if name not in self.collections:
            self.collections[name] = MemoryCollection(name)
        return self.collections[name]

    def get_collection(self, name):
        return self[name]

class DatabaseManager:
    client: AsyncIOMotorClient = None
    db = None
    is_fallback: bool = False

db_manager = DatabaseManager()

async def connect_to_mongo():
    try:
        db_manager.client = AsyncIOMotorClient(settings.MONGODB_URL, serverSelectionTimeoutMS=2000)
        # Test connection
        await db_manager.client.admin.command('ping')
        db_manager.db = db_manager.client[settings.DATABASE_NAME]
        db_manager.is_fallback = False
        logger.info("Connected to MongoDB successfully.")
    except Exception as e:
        logger.warning(f"MongoDB connection unavailable ({e}). Using in-memory database fallback.")
        db_manager.db = MemoryDatabase()
        db_manager.is_fallback = True

async def close_mongo_connection():
    if db_manager.client:
        db_manager.client.close()
        logger.info("Closed MongoDB connection.")

def get_database():
    return db_manager.db
