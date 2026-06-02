import discord
from discord.ext import commands
from discord import app_commands


class Startup(commands.Cog):

    def __init__(self, client: commands.Bot):
        self.client = client

    @commands.Cog.listener()
    async def on_ready(self):
        print(f'Discord.py version {discord.__version__} is ready! ')
        print(f"//-> {self.client.user} is online!")
        channel = self.client.get_channel(1317909770522333196)
        su_mess = discord.Embed(
            title=f"{self.client.user} is ready !",
            description=f'''
            //-> {self.client.user} is online!
            //-> Use slash commands
            ''',
        )
        await channel.send(embed=su_mess)
        
    # @commands.Cog.listener()
    # async def on_resume(self):
    #     print(f'Discord.py version {discord.__version__} is resumed! ')
    #     print(f"//-> {self.client.user} is online!")
    #     channel = self.client.get_channel(1317909770522333196)
    #     su_mess = discord.Embed(
    #         title="Firecamp is resumed !",
    #         description=f'''
    #         //-> {self.client.user} is online!
    #         //-> Use slash commands
    #         ''',
    #     )
    #     await channel.send(embed=su_mess)


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Startup(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Startup.py ")
    except Exception as e:
        print(e)
