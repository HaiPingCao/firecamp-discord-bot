import discord
from discord import app_commands
from discord.ext import commands
import utils.sys_utils as utils


class Settings(commands.Cog):
    def __init__(self, client):
        self.client = client

    @app_commands.command(name="setchannel", description="Set the bot channel")
    @app_commands.guild_only()
    async def setchannel(
        self,
        interaction: discord.Interaction,
        log: discord.TextChannel | None = None,
        bot: discord.TextChannel | None = None,
    ):
        #! Check permission
        if await utils.check_authorization(self.client, interaction) == -1:
            await interaction.response.send_message("Admins only.", ephemeral=True)
            return
        #! Check if at least one channel is provided
        if log is None and bot is None:
            await interaction.response.send_message(
                "Provide at least one channel.", ephemeral=True
            )
            return
        # * Set channels
        msg = ""

        if bot is not None:
            changed = await self.client.db.set_channels(
                interaction.guild_id, bot_channel_id=bot.id
            )
            msg += (
                f"Bot channel set to {bot.mention}\n"
                if changed
                else "Bot channel already set to that channel.\n"
            )
        if log is not None:
            changed = await self.client.db.set_channels(
                interaction.guild_id, log_channel_id=log.id
            )
            msg += (
                f"Log channel set to {log.mention}"
                if changed
                else "Log channel already set to that channel."
            )
        await interaction.response.send_message(msg, ephemeral=True)

    @app_commands.command(name="permissions", description="List all mods")
    async def permissions(self, interaction: discord.Interaction):
        permission_level = await utils.check_authorization(self.client, interaction)
        await interaction.response.send_message(
            f"Permission level: {permission_level}",
            ephemeral=True,
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(Settings(bot))
