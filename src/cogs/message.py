import discord
import asyncio
from discord import app_commands
from discord.ext import commands


class Message(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    @app_commands.command(name="clear", description="Purge the chat")
    async def clear(self, interaction: discord.Interaction, limit: int):
        """Purge the chat"""
        try:
            if limit <= 100:
                await interaction.response.defer()
                await interaction.channel.purge(  # type: ignore
                    limit=limit
                )  # pyright: ignore[reportOptionalMemberAccess, reportAttributeAccessIssue]
                embed = discord.Embed(
                    description=f"Purged {limit} message(s)", color=0x3375FF
                )
                await interaction.channel.send(  # type: ignore
                    embed=embed
                )  # pyright: ignore[reportOptionalMemberAccess, reportAttributeAccessIssue]

                # await interaction.channel.purge(limit=limit)  # type: ignore
                # await interaction.response.defer(thinking=True)
                # await asyncio.sleep(1)
                # await interaction.followup.send(
                #     f"{interaction.user.mention} has CLEARED {limit} message(s)"
                # )
            else:
                await interaction.response.send_message(
                    "CANNOT DELETE MORE THAN 100 MESSAGES"
                )
        except Exception as e:
            embed = discord.Embed(
                title="Error", description=e, color=discord.Color.dark_red()
            )
            print(f"Error:{e}")
            await interaction.response.send_message(embed=embed)

    @app_commands.command(name="direct", description="Send a direct message to a user")
    async def direct(
        self, interaction: discord.Interaction, user: discord.User, message: str
    ):
        """Send direct message (DM) to user member"""
        try:
            import datetime as dt

            tt = dt.datetime.now()
            ta = tt.strftime("%d/%m/%Y, %H:%M:%S")
            embed = discord.Embed(title=f"From {interaction.user}", description=message)
            await user.send(embed=embed)
            await interaction.response.send_message(f"Sent !")
        except Exception as e:
            embed = discord.Embed(
                title="Error", description=e, color=discord.Color.dark_red()
            )
            print(f"Error:{e}")
            await interaction.response.send_message(embed=embed)


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Message(client))
