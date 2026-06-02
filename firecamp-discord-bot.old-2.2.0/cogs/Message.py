import discord
from discord import app_commands
from discord.ext import commands


class Message(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    @app_commands.command(name="clear", description="This command will clear a lot of messages (< 100) "
                                                    "messages")
    async def clear(self, interaction: discord.Interaction, limit: int):
        try:
            if limit <= 100:
                
                    await interaction.response.defer()
                    await interaction.channel.purge(limit=limit)
                    embed = discord.Embed(description=f"Purged {limit} message(s)", color=0x3375FF)
                    await interaction.channel.send(embed=embed)
                
                # await interaction.channel.purge(limit=input)
                # await interaction.response.defer(thinking=True)
                # await asyncio.sleep(1)
                # await interaction.followup.send(f"{interaction.user.mention} has CLEARED {input} message(s)")
            # else:
            #     await interaction.response.send_message("CANNOT DELETE MORE THAN 100 MESSAGES")
        except Exception as e:
            embed = discord.Embed(
                title="Error",
                description=e,
                color=discord.Color.dark_red()
            )
            print(f"Error:{e}")
            await interaction.response.send_message(embed=embed)

    @app_commands.command(name="direct", description="Send direct message (DM) to user member")
    async def direct(self, interaction: discord.Interaction, user: discord.User, message: str):
        try:
            import datetime as dt
            tt = dt.datetime.now()
            ta = tt.strftime("%d/%m/%Y, %H:%M:%S")
            
            embed = discord.Embed(
                title=f"From {interaction.user}",
                description=message
            )
            await user.send(embed=embed)
            await interaction.response.send_message(f"Sent !")
        except Exception as e:
            embed = discord.Embed(
                title="Error",
                description=e,
                color=discord.Color.dark_red()
            )
            print(f"Error:{e}")
            await interaction.response.send_message(embed=embed)


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Message(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Message.py ")
    except Exception as e:
        print(e)
