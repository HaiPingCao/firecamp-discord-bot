import discord
import os
from discord.ext import commands
import utils.sys_utils as utils
import config as cfg

cogs = utils.get_cogs()


class BotCli(commands.Bot):
    def __init__(self, initial_extensions=cogs):
        super().__init__(intents=discord.Intents.all(), command_prefix=">")
        self.initial_extensions = initial_extensions
        self.synced = False

    async def setup_hook(self):
        for extension in self.initial_extensions:
            await self.load_extension(extension)
        sync_c = await self.tree.sync()
        print(f"Synced {len(sync_c)} command(s)")


intents = discord.Intents.all()
client = BotCli()


if __name__ == "__main__":
    client.run(cfg.TOKEN, reconnect=True)  # type: ignore
