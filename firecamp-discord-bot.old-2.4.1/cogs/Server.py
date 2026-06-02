import discord
from discord.ext import commands
from discord import app_commands

import platform
import socket
import requests
# import subprocess
import os

# from pythonping import ping
# from tcppinglib import tcpping
from mcstatus import JavaServer

class Server(commands.Cog):
    def __init__(self, client):
        self.client = client
        self.modlist = [841524772503945237, 896667297983365180]

    def check_Mod(self, ctx):
        if ctx.author.id in self.modlist:
            return ctx.author.id in self.modlist

    class ServerInfo(discord.ui.Select):
        def __init__(self, client):
            self.client = client  # Store the client instance
            # Options
            options = [
                discord.SelectOption(label="Device Info", description="Get Device Information", value="dvci"),
                discord.SelectOption(label="Ping", description="Get Bot Ping", value="ping"),
            ]
            super().__init__(placeholder="Server Information", min_values=1, max_values=1, options=options)

        def SysInfo(self):
            # System
            plt_sys = platform.system()
            host_name = platform.node()
            usr_name = os.getlogin()
            local_ip = socket.gethostbyname(host_name)
            ip = requests.get('https://checkip.amazonaws.com').text.strip()
            
            return plt_sys, host_name, usr_name, local_ip, ip

        async def callback(self, interaction: discord.Interaction):
            option = self.values[0]

            if option == "dvci":
                hwi = self.SysInfo()
                embed = discord.Embed(
                    title="Server Information",
                    description=f"Operating System:  ```{hwi[0]}```\n"
                                f"Public IP:         ```{hwi[4]}```\n"
                                f"Local IP:          ```{hwi[3]}```\n"
                                f"User@Host:         ```{hwi[2]}@{hwi[1]}```\n"
                )

                await interaction.response.send_message(embed=embed)

            elif option == "ping":
                # get latency
                latency = round(self.client.latency * 1000)
                embed = discord.Embed(
                    title="Latency",
                    description=f'Pong! Bounce back after {latency} ms\n{interaction.user.mention}',
                    color=discord.Color.green()
                )
                await interaction.response.send_message(embed=embed)

    @app_commands.command()
    @commands.check(check_Mod)
    async def info(self, interaction: discord.Interaction):
        """Get Server Information"""
        try:
            embed = discord.Embed(
                title="Server Information",
                description="Get server information", )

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

    @app_commands.command(name="mc")
    async def mc(self, interaction: discord.Interaction, address: str) -> None:
        """Check minecraft server status [Address:Port (optional)]"""
        await interaction.response.defer()
        ms = JavaServer.lookup("mc.hpingc.io.vn")
        stat = ms.status()
        embed = discord.Embed(
            title="Minecraft server status",
            description=f'''
                Online/Max:             `{stat.players.online}/{stat.players.max}`\n
                Latency:                `{round(stat.latency, 3)} ms`\n
                Version:                `{stat.version.name}`\n
                Enforces Secure Chat:   `{stat.enforces_secure_chat}`\n
            ''',
            color=discord.Color.green()
            )
        await interaction.followup.send(embed=embed)




async def setup(client: commands.Bot) -> None:
    await client.add_cog(Server(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Server.py ")
    except Exception as e:
        print(e)
