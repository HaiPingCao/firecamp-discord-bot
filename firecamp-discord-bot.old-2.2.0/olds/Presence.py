import discord
from discord.ext import commands, tasks
from itertools import cycle


class PresenceCog(commands.Cog):
    def __init__(self, client):
        self.client = client
        self.status = cycle(['First status', 'Second status', 'Third status'])
        print("Presence.py loaded")

    @commands.Cog.listener()
    async def on_ready(self):
        self.change_status.start()

    @tasks.loop(seconds=3.0)
    async def change_status(self):
        await self.client.change_presence(activity=discord.Game(next(self.status)))

    @change_status.before_loop
    async def before_change_status(self):
        await self.client.wait_until_ready()

    # async def status_task(self):
    #     while True:
    #         await self.client.change_presence(status=discord.Status.online, activity=discord.Game('Defaut prefix: !'))
    #         await asyncio.sleep(1)
    #         await self.client.change_presence(status=discord.Status.online, activity=discord.Game(f'dang'))
    #         await asyncio.sleep(1)
    #         await self.client.change_presence(status=discord.Status.online, activity=discord.Game('chua co'))
    #         await asyncio.sleep(1)


async def setup(client):
    await client.add_cog(PresenceCog(client))
