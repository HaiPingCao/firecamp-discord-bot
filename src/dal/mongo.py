import json
from datetime import datetime, timezone
from pathlib import Path

from pymongo import AsyncMongoClient

TEMPLATE = json.loads(
    (Path(__file__).parent / "db_template.json").read_text(encoding="utf-8")
)
BOT_CONFIG = TEMPLATE["bot_config"]
GUILD_DEFAULTS = TEMPLATE["guild_defaults"]
SCHEMA_VERSION = BOT_CONFIG["schema_version"]


class Database:
    def __init__(self, uri: str, name: str = "discord_bot"):
        self.client = AsyncMongoClient(uri)
        self.db = self.client[name]
        self.config = self.db["bot_config"]
        self.guilds = self.db["guilds"]

    async def init(self, owner_id: int, reset: bool = False):
        """Idempotent. Call on startup, or from an owner-only command with reset=True."""
        if reset:
            await self.config.delete_many({})
            await self.guilds.delete_many({})
        await self.config.update_one(
            {"_id": "config"},
            {
                "$setOnInsert": {
                    **{k: v for k, v in BOT_CONFIG.items() if k != "_id"},
                    "owner_id": owner_id,
                }
            },
            upsert=True,
        )

    async def ensure_guild(self, guild_id: int) -> bool:
        """Returns True if the guild document was created, False if it already existed."""
        result = await self.guilds.update_one(
            {"_id": guild_id},
            {
                "$setOnInsert": {
                    **GUILD_DEFAULTS,
                    "created_at": datetime.now(timezone.utc),
                }
            },
            upsert=True,
        )
        return result.upserted_id is not None

    async def get_guild(self, guild_id: int) -> dict:
        await self.ensure_guild(guild_id)
        return await self.guilds.find_one({"_id": guild_id})

    async def set_channels(
        self, guild_id: int, log_channel_id=None, bot_channel_id=None
    ):
        fields = {}
        if log_channel_id is not None:
            fields["log_channel_id"] = log_channel_id
        if bot_channel_id is not None:
            fields["bot_channel_id"] = bot_channel_id
        if fields:
            await self.guilds.update_one(
                {"_id": guild_id}, {"$set": fields}, upsert=True
            )

    async def reset_guild(self, guild_id: int):
        await self.guilds.delete_one({"_id": guild_id})
        await self.ensure_guild(guild_id)
