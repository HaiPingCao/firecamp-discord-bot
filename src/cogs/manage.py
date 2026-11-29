import discord
from discord.ext import commands
from discord import app_commands

import utils.sys_utils as utils


class Manage(commands.Cog):
    def __init__(self, client):
        self.client = client

    @app_commands.command(name="ping", description="Get Bot Ping")
    async def ping(self, interaction: discord.Interaction):
        """Get Bot Ping"""
        latency = round(self.client.latency * 1000)
        embed = discord.Embed(
            title="Latency",
            description=f"Pong! Bounce back after {latency} ms\n{interaction.user.mention}",
        )
        await interaction.response.send_message(embed=embed)

    # * Auto complete for bot reloader fuction
    async def rl_autocomplete(
        self, interaction: discord.Interaction, current: str
    ) -> list[app_commands.Choice[str]]:
        return [
            app_commands.Choice(name=cog.split(".")[-1], value=cog)
            for cog in self.client.cogs
            if current.lower() in cog.lower()
        ]

    @app_commands.command(name="reload", description="Reload Cogs")
    @app_commands.autocomplete(cog=rl_autocomplete)
    async def reload(self, interaction: discord.Interaction, cog: str):
        #! Check permission
        if utils.check_authorization(self.client, interaction) != 0:
            await interaction.response.send_message(
                "You are not authorized to use this command.", ephemeral=True
            )
            return  #! exit if not authorized
        if cog not in self.client.cogs:
            await interaction.response.send_message(
                f"`{cog}` is not a valid cog.", ephemeral=True
            )
            return
        await self.client.reload_extension(cog)
        ms = f'RELOADED: `{cog.split(".")[-1]}`'
        await interaction.response.send_message(ms)
        print(ms)


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Manage(client))
