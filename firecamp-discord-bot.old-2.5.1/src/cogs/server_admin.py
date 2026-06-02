import discord
from discord.ext import commands
from discord import app_commands


class ServerAdmin(commands.Cog):
    def __init__(self, client):
        self.client = client
        self.mongo = client.mongo


    @app_commands.command(name="setlog", description="Set the log channel for the server")
    @app_commands.checks.has_permissions(administrator=True)
    async def setlog(self, interaction: discord.Interaction, channel: discord.TextChannel):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This command can only be used inside a server.",
                ephemeral=True,
            )
            return

        self.mongo.create_guild_settings(interaction.guild.id)
        self.mongo.set_log_channel(interaction.guild.id, channel.id)

        await interaction.response.send_message(f"Log channel set to {channel.mention}")

    @app_commands.command(name="setbotchannel", description="Set the bot channel for the server")
    @app_commands.checks.has_permissions(administrator=True)
    async def setbotchannel(self, interaction: discord.Interaction, channel: discord.TextChannel):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This command can only be used inside a server.",
                ephemeral=True,
            )
            return

        self.mongo.create_guild_settings(interaction.guild.id)
        self.mongo.set_bot_channel(interaction.guild.id, channel.id)

        await interaction.response.send_message(f"Bot channel set to {channel.mention}")
        
            
    @app_commands.command(name="addmod", description="Add a user as a server moderator")
    @app_commands.checks.has_permissions(administrator=True)
    async def addmod(self, interaction: discord.Interaction, member: discord.Member):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This command can only be used inside a server.",
                ephemeral=True,
            )
            return

        self.mongo.add_server_mod(interaction.guild.id, member.id)

        await interaction.response.send_message(f"{member.mention} added as server mod")


    @app_commands.command(name="removemod", description="Remove a user from server moderators")
    @app_commands.checks.has_permissions(administrator=True)
    async def removemod(self, interaction: discord.Interaction, member: discord.Member):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This command can only be used inside a server.",
                ephemeral=True,
            )
            return

        self.mongo.remove_server_mod(interaction.guild.id, member.id)

        await interaction.response.send_message(f"{member.mention} removed from server mod")


    @app_commands.command(name="settings", description="View server settings")
    @app_commands.checks.has_permissions(administrator=True)
    async def settings(self, interaction: discord.Interaction):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This command can only be used inside a server.",
                ephemeral=True,
            )
            return

        data = self.mongo.get_guild_settings(interaction.guild.id)

        if data is None:
            self.mongo.create_guild_settings(interaction.guild.id)
            data = self.mongo.get_guild_settings(interaction.guild.id)

        await interaction.response.send_message(
            f"Log channel: {data.get('log_channel')}\n"
            f"Bot channel: {data.get('bot_channel')}\n"
            f"Server mods: {data.get('server_mod')}"
        )


async def setup(client: commands.Bot) -> None:
    await client.add_cog(ServerAdmin(client))
