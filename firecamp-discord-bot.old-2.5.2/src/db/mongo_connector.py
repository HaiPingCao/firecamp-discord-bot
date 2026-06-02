# mongo_connector.py

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database


def create_bot_global_settings(bot_owner_id: int | str) -> dict:
    return {
        "_id": "bot_global_settings",
        "bot_owner_id": str(bot_owner_id),
    }


def create_guild_settings(guild_id: int | str) -> dict:
    return {
        "_id": str(guild_id),
        "server_mod": [],
        "log_channel": "",
        "bot_channel": "",
    }


class MongoConnector:
    def __init__(
        self,
        host: str,
        port: int,
        username: str,
        password: str,
        db_name: str,
        collection_name: str,
    ):
        self.mongo_uri = (
            f"mongodb://{username}:{password}@{host}:{port}/"
            f"?authSource=admin"
        )

        self.client: MongoClient = MongoClient(
            self.mongo_uri,
            serverSelectionTimeoutMS=5000,
        )

        self.db: Database = self.client[db_name]
        self.collection: Collection = self.db[collection_name]

    def ping(self) -> bool:
        try:
            self.client.admin.command("ping")
            return True
        except Exception:
            return False

    def close(self) -> None:
        self.client.close()

    def create_global_settings(self, bot_owner_id: int | str) -> None:
        payload = create_bot_global_settings(bot_owner_id)

        self.collection.update_one(
            {"_id": payload["_id"]},
            {"$setOnInsert": payload},
            upsert=True,
        )

    def get_global_settings(self) -> dict | None:
        return self.collection.find_one({"_id": "bot_global_settings"})

    def set_bot_owner_id(self, bot_owner_id: int | str) -> None:
        self.collection.update_one(
            {"_id": "bot_global_settings"},
            {"$set": {"bot_owner_id": str(bot_owner_id)}},
            upsert=True,
        )

    def create_guild_settings(self, guild_id: int | str) -> None:
        payload = create_guild_settings(guild_id)

        self.collection.update_one(
            {"_id": payload["_id"]},
            {"$setOnInsert": payload},
            upsert=True,
        )

    def get_guild_settings(self, guild_id: int | str) -> dict | None:
        return self.collection.find_one({"_id": str(guild_id)})

    def set_log_channel(self, guild_id: int | str, channel_id: int | str) -> None:
        self.collection.update_one(
            {"_id": str(guild_id)},
            {
                "$setOnInsert": {
                    "_id": str(guild_id),
                    "server_mod": [],
                    "bot_channel": "",
                },
                "$set": {
                    "log_channel": str(channel_id),
                },
            },
            upsert=True,
        )

    def set_bot_channel(self, guild_id: int | str, channel_id: int | str) -> None:
        self.collection.update_one(
            {"_id": str(guild_id)},
            {
                "$setOnInsert": {
                    "_id": str(guild_id),
                    "server_mod": [],
                    "log_channel": "",
                },
                "$set": {
                    "bot_channel": str(channel_id),
                },
            },
            upsert=True,
        )

    def add_server_mod(self, guild_id: int | str, user_id: int | str) -> None:
        self.collection.update_one(
            {"_id": str(guild_id)},
            {
                "$setOnInsert": {
                    "_id": str(guild_id),
                    "log_channel": "",
                    "bot_channel": "",
                },
                "$addToSet": {
                    "server_mod": str(user_id),
                },
            },
            upsert=True,
        )

    def remove_server_mod(self, guild_id: int | str, user_id: int | str) -> None:
        self.collection.update_one(
            {"_id": str(guild_id)},
            {"$pull": {"server_mod": str(user_id)}},
        )

    def is_server_mod(self, guild_id: int | str, user_id: int | str) -> bool:
        data = self.get_guild_settings(guild_id)

        if data is None:
            return False

        return str(user_id) in data.get("server_mod", [])