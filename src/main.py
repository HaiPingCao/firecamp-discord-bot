import discord
import os
from discord.ext import commands
from dotenv import load_dotenv
from dal.mongo import Database
import utils.sys_utils as utils
from pathlib import Path

cogs = utils.get_cogs()
load_dotenv(Path(__file__).parent / ".env")


class BotClient(commands.Bot):
    def __init__(self, initial_extensions=cogs):
        super().__init__(intents=discord.Intents.all(), command_prefix=">")
        self.initial_extensions = initial_extensions
        self.synced = False
        self.db = Database(os.getenv("MONGO_URI"))  # type: ignore

    async def setup_hook(self):
        # Load DB into the bot
        created = await self.db.init(owner_id=int(os.getenv("OWNER_ID")))  # type: ignore
        print("Database initialized" if created else "Database loaded")
        # Load all the extensions (cogs) specified in the initial_extensions list
        for extension in self.initial_extensions:
            await self.load_extension(extension)
        sync_c = await self.tree.sync()
        print(f"Synced {len(sync_c)} command(s)")


intents = discord.Intents.all()
client = BotClient()


if __name__ == "__main__":
    print(f"Running bot on branch: {utils.get_git_branch()}")
    client.run(os.getenv("TOKEN"), reconnect=True)  # type: ignore
