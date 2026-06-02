import discord
from discord import app_commands
from discord.ext import commands


class delmess(app_commands.Group):

    @app_commands.command()
    async def clr(self, interaction: discord.Interaction, num: int) -> None:
        """/clear"""
        if num > 101:
            resp_n = discord.Embed(
                title="Firecamp",
                description="Delete the message\nCANNOT DELETE MORE THAN 100 MESSAGES",
                color=0xea7035
            )
            await interaction.response.send_message(embed=resp_n, ephemeral=True)
        else:
            resp_y = discord.Embed(
                title="Firecamp",
                description="Delete the message\nCLEARED",
                color=0xea7035
            )
            await interaction.channel.purge(limit=num)
            await interaction.response.send_message(embed=resp_y, ephemeral=True)

    @commands.command()
    async def clr(self, ctx, amount=100):
        await ctx.channel.purge(limit=amount)
        await ctx.send('CLEARED')

    @commands.Cog.listener()
    async def on_message_edit(self, before, after):
        await before.channel.send(
            f'{before.author} edit a messages.\n'
            f'{before.content}\n'
            f'{after.content}'
           )



