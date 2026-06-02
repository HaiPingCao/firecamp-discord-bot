import discord
from discord.ext import commands
from discord import app_commands


class Server(commands.Cog):
    def __init__(self, client):
        self.client = client

    class ServerInfo(discord.ui.Select):
        def __init__(self):
            options = [
                discord.SelectOption(label="Network Info", description="Get Network Information", value="net"),
                # discord.SelectOption(label="VPN status", description="Get server VPN status", value="SeVPN"),
            ]
            super().__init__(placeholder="Server Information", min_values=1, max_values=1, options=options)

        async def callback(self, interaction: discord.Interaction):
            if self.values[0] == "net":

                import platform
                import socket
                import requests
                import os

                plt_sys = platform.system()
                host_name = platform.node()
                usr_name = os.getlogin()
                local_ip = socket.gethostbyname(host_name)
                ip = requests.get('https://checkip.amazonaws.com').text.strip()

                SysInfo = discord.Embed(
                    title="Server Information",
                    description=f"Operating System: ```{plt_sys}```\n"
                                f"Public IP:        ```{ip}```\n"
                                f"Local IP:         ```{local_ip}```\n"
                                f"Username@Hostname:```{usr_name}@{host_name}```\n"
                                f"SSH:              ```ssh {usr_name}@{ip}```\n"
                )

                await interaction.response.send_message(embed=SysInfo)

            # elif self.values[0] == "SeVPN":
            #     await interaction.response.send_message(f"Deprecated ⚠️")


    # member.id ==
    @app_commands.command()
    async def info(self, interaction: discord.Interaction):
        try:
            """Get server information"""
            embed = discord.Embed(
                title="Server Information",
                description="Get server information", )

            view = discord.ui.View()
            server_info_instance = self.ServerInfo()  # Instantiate the serv_info class
            view.add_item(server_info_instance)

            await interaction.response.send_message(embed=embed, view=view)
        except Exception as e:
            embed = discord.Embed(
                title="Error handler",
                description=e,
                color=discord.Color.dark_red()
            )
            print(f"Error:{e}")
            await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Server(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Server.py ")
    except Exception as e:
        print(e)
