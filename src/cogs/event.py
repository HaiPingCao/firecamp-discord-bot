import discord
from discord import client
from discord.ext import commands
import utils.sys_utils as utils
import asyncio


class Event(commands.Cog):
    def __init__(self, client):
        self.client = client
        self.bot_version = utils.get_git_branch()

    # Bot presence status task
    async def status_task(self):
        while True:
            await self.client.change_presence(
                status=discord.Status.online,
                activity=discord.Game(f"Bot under development, {self.bot_version} ⚠️"),
            )
            await asyncio.sleep(5)
            await self.client.change_presence(
                status=discord.Status.online,
                activity=discord.Game("Using Slash Commands [/]"),
            )
            await asyncio.sleep(5)

    # Start the status task when the bot is ready
    @commands.Cog.listener()
    async def on_ready(self):
        print(
            'Logged in as: "{0.user.name}" Bot user id: "{0.user.id}"'.format(
                self.client
            )
        )
        print(f"Discord.py version {discord.__version__}")
        print(f"Bot Version: {self.bot_version}")
        print(f"//-> {self.client.user} is online!")

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        print(error)

    @commands.Cog.listener()
    async def on_guild_join(self, guild):
        # mongo.create_guild_settings(guild_id=guild.id)
        print(f"Created settings for guild: {guild.name}")


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Event(client))
