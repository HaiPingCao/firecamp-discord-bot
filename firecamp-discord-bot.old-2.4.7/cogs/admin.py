import discord
from discord.ext import commands
from discord import app_commands

import platform
import socket
import requests
import os

from utils.essential import *

class Admin(commands.Cog):
    def __init__(self, client):
        self.client = client
        
    class ServerInfo(discord.ui.Select):
        def __init__(self, client):
            self.client = client  # Store the client instance
            # Options
            options = [
                discord.SelectOption(label="Ping", description="Get Bot Ping", value="ping"),
            ]
            super().__init__(placeholder="Server Information", min_values=1, max_values=1, options=options)

        async def callback(self, interaction: discord.Interaction):
            option = self.values[0]
            if option == "ping":
                # get latency
                latency = round(self.client.latency * 1000)
                embed = discord.Embed(
                    title="Latency",
                    description=f'Pong! Bounce back after {latency} ms\n{interaction.user.mention}',
                )
                await interaction.response.send_message(embed=embed)

    @app_commands.command()
    async def info(self, interaction: discord.Interaction):
        """Get Server Information"""
        try:
            embed = discord.Embed(
                title="Server Information",
                )

            view = discord.ui.View()
            server_info_instance = self.ServerInfo(self.client)  # Pass the client instance
            view.add_item(server_info_instance)

            await interaction.response.send_message(embed=embed, view=view)
        except Exception as e:
            embed = discord.Embed(
                title="Error handler",
                description=str(e),
                color=discord.Color.dark_red()
            )
            print(f"Error:{e}")
            await interaction.response.send_message(embed=embed, ephemeral=True)



async def setup(client: commands.Bot) -> None:
    await client.add_cog(Admin(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Admin.py ")
    except Exception as e:
        print(e)
