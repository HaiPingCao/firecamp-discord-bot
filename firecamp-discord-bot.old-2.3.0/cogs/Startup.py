import discord
from discord.ext import commands
from discord import app_commands


class Startup(commands.Cog):

    def __init__(self, client: commands.Bot):
        self.client = client

    # Show bot ready in client terminal
    @commands.Cog.listener()
    async def on_ready(self):
        print(f'Discord.py version {discord.__version__} is ready! ')
        print(f"//-> {self.client.user} is online!")
    
    # Check client to discord latency
    @app_commands.command(name="ping")
    async def ping(self, interaction: discord.Interaction) -> None:
        """Whats my ping?"""
        latency = round(self.client.latency * 1000)
        embed = discord.Embed(
            title="Latency",
            description=f'Pong! Bounce back after {latency} ms\n{interaction.user.mention}',
            color=discord.Color.green()
            )
        await interaction.response.send_message(embed=embed)
        
        
async def setup(client: commands.Bot) -> None:
    await client.add_cog(Startup(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Startup.py ")
    except Exception as e:
        print(e)
