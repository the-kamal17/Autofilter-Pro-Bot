import asyncio
from datetime import datetime, timedelta
from pymongo import MongoClient

class Database:
    def __init__(self, uri, name):
        self.client = MongoClient(
            uri,
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=10000,
            socketTimeoutMS=10000,
        )
        self.db = self.client[name]
        self.users = self.db.users
        self.files = self.db.files
        self.premium = self.db.premium

        self.files.create_index(
            [("file_name", "text"), ("caption", "text")],
            name="file_text_search",
        )
        self.files.create_index("file_unique_id", unique=True, name="file_unique")

    async def ping(self):
        await asyncio.to_thread(self.client.admin.command, "ping")

    async def add_user(self, user_id):
        await asyncio.to_thread(
            self.users.update_one,
            {"_id": user_id},
            {"$setOnInsert": {"joined": datetime.utcnow()}},
            upsert=True,
        )

    async def user_count(self):
        return await asyncio.to_thread(self.users.count_documents, {})

    async def add_file(self, data):
        await asyncio.to_thread(
            self.files.update_one,
            {"file_unique_id": data["file_unique_id"]},
            {"$set": data},
            upsert=True,
        )

    async def file_count(self):
        return await asyncio.to_thread(self.files.count_documents, {})

    async def search_files(self, query, limit=10):
        def run():
            return list(
                self.files.find({"$text": {"$search": query}})
                .sort([("file_name", 1)])
                .limit(limit)
            )
        return await asyncio.to_thread(run)

    async def get_file(self, object_id):
        return await asyncio.to_thread(self.files.find_one, {"_id": object_id})

    async def premium_count(self):
        return await asyncio.to_thread(
            self.premium.count_documents,
            {"expires": {"$gt": datetime.utcnow()}},
        )

    async def set_premium(self, user_id, days):
        expires = datetime.utcnow() + timedelta(days=days)
        await asyncio.to_thread(
            self.premium.update_one,
            {"_id": user_id},
            {"$set": {"expires": expires}},
            upsert=True,
        )

    async def is_premium(self, user_id):
        item = await asyncio.to_thread(
            self.premium.find_one,
            {"_id": user_id},
        )
        return bool(item and item.get("expires", datetime.min) > datetime.utcnow())
