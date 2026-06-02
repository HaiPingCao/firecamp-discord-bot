import discord
from discord.ext import commands
from discord import app_commands

from main import IsMod

class RoleBot(commands.Cog):
    def __init__(self, client):
        self.client = client
        self.modlist = [841524772503945237]








async def setup(client: commands.Bot) -> None:
    await client.add_cog(RoleBot(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in RoleBot.py ")
    except Exception as e:
        print(e)
