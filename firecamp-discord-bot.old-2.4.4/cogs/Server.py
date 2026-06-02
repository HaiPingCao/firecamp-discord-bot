import discord
from discord.ext import commands
from discord import app_commands

import platform
import socket
import requests
import os

from utils.Essential import *


from mcstatus import JavaServer

class Server(commands.Cog):
    def __init__(self, client):
        self.client = client


    # @app_commands.command(name="mc")
    # async def mc(self, interaction: discord.Interaction, address: str) -> None:
    #     """Check minecraft server status [Address:Port (optional)]"""
    #     await interaction.response.defer()
    #     ms = JavaServer.lookup("mc.hpingc.io.vn")
    #     stat = ms.status()
    #     embed = discord.Embed(
    #         title="Minecraft server status",
    #         description=f'''
    #             Online/Max:             `{stat.players.online}/{stat.players.max}`\n
    #             Latency:                `{round(stat.latency, 3)} ms`\n
    #             Version:                `{stat.version.name}`\n
    #             Enforces Secure Chat:   `{stat.enforces_secure_chat}`\n
    #         ''',
    #     )
    #     await interaction.followup.send(embed=embed)


    class ServerInfo(discord.ui.Select):
        def __init__(self, client):
            self.client = client  # Store the client instance
            # Options
            options = [
                discord.SelectOption(label="Device Info", description="Get Device Information", value="device_info"),
                discord.SelectOption(label="Guild Info", description="Get guild information", value="guild_info"),
                discord.SelectOption(label="Ping", description="Get Bot Ping", value="ping"),
            ]
            super().__init__(placeholder="Server Information", min_values=1, max_values=1, options=options, timeout = 60)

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

            if option == "device_info":
                hwi = self.SysInfo()
                embed = discord.Embed(
                    title="Server Information",
                    description=f"Operating System:```{hwi[0]}```\n"
                                f"Public IP:```{hwi[4]}```\n"
                                f"Local IP:```{hwi[3]}```\n"
                )

                await interaction.response.send_message(embed=embed)

            elif option == "ping":
                # get latency
                latency = round(self.client.latency * 1000)
                embed = discord.Embed(
                    title="Latency",
                    description=f'Pong! Bounce back after {latency} ms\n{interaction.user.mention}',
                )
                await interaction.response.send_message(embed=embed)

            elif option == "guild_info":
                import json
                gid = interaction.guild.id
                with open('./data/DB.json', 'r') as f:
                    data = json.load(f)
                    modlist = data[str(gid)]["modlist"]
                
                embed = discord.Embed(
                    title="Guild Information",
                    description=f"Guild Name:```{interaction.guild.name}```\n"
                                f"Guild ID:```{gid}```\n"
                                f"Guild Owner:```{interaction.guild.owner}```\n"
                                f"Modlist:```{modlist[0]}```\n"
                )

                await interaction.response.send_message(embed=embed)

    @IsBotOwner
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


    class CfModID(discord.ui.Modal, title="Server Configuration"):
        ModID = discord.ui.TextInput(
            label="Mod ID",
            style=discord.TextStyle.short,
            placeholder="Mod ID here",
            required=False
        )

        async def on_submit(self, interaction: discord.Interaction):
            pass
            
        async def on_error(self, interaction: discord.Interaction, error: Exception):
            await interaction.response.send_message(f"An error occurred: {error}", ephemeral=True)


    class ServerConfig(discord.ui.Select):
        def __init__(self, client):
            self.client = client  # Store the client instance
            # Options
            options = [
                discord.SelectOption(label="Change server log channel", description="Change server log channel", value="edit_log_channel"),
                discord.SelectOption(label="Change server mod list", description="Change server mod list", value="edit_mod_list"),
            ]
            super().__init__(placeholder="Server Information", min_values=1, max_values=1, options=options)


        async def callback(self, interaction: discord.Interaction):
            option = self.values[0]

            if option == "edit_log_channel":
                pass
            if option == "edit_mod_list":
                await interaction.response.send_modal(self.CfModID())

    # @app_commands.command()
    # async def config(self, interaction: discord.Interaction):
    #     """Get Server Information"""
    #     try:
    #         embed = discord.Embed(
    #             title="Change Server Configuration",
    #             )

    #         view = discord.ui.View()
    #         server_info_instance = self.ServerInfo(self.client)  # Pass the client instance
    #         view.add_item(server_info_instance)

    #         await interaction.response.send_message(embed=embed, view=view)
    #     except Exception as e:
    #         embed = discord.Embed(
    #             title="Error handler",
    #             description=str(e),
    #             color=discord.Color.dark_red()
    #         )
    #         print(f"Error:{e}")
    #         await interaction.response.send_message(embed=embed, ephemeral=True)



async def setup(client: commands.Bot) -> None:
    await client.add_cog(Server(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Server.py ")
    except Exception as e:
        print(e)
