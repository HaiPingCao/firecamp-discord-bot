import discord
from discord.ext import commands
from discord import app_commands

from main import IsMod

class RoleBot(commands.Cog):
    def __init__(self, client):
        self.client = client
        
    @app_commands.command(name="role", description="Add role to user")
    # @app_commands.checks.has_permissions(administrator=True)
    async def role(self, interaction: discord.Interaction, user: discord.User, role: discord.Role):
        # await user.add_roles(role)
        raise NotImplementedError
            

async def setup(client: commands.Bot) -> None:
    await client.add_cog(RoleBot(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in RoleBot.py ")
    except Exception as e:
        print(e)
