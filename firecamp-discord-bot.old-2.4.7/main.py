import asyncio
import discord
import os
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
import json
import utils.sys_utils as utils


load_dotenv()
cogs = utils.get_cogs();
bot_version = utils.get_version();


class BotCli(commands.Bot):
    def __init__(self,initial_extensions=cogs):
        super().__init__(intents=discord.Intents.all(),command_prefix=">")
        self.initial_extensions = initial_extensions
        self.synced = False

    async def setup_hook(self):
        for extension in self.initial_extensions:
            await self.load_extension(extension)


intents = discord.Intents.all()
client = BotCli()


# client.remove_command("help")


@client.event
async def on_command_error(ctx, error):
    print(error)


@client.event
async def on_ready():
    print('Logged in as: "{0.user.name}" Bot user id: "{0.user.id}"'.format(client))
    print(f'Discord.py version {discord.__version__}')
    print(f'Bot Version: {bot_version}')
    print(f"//-> {client.user} is online!")
    # channel = client.get_channel(1317909770522333196)
    # su_mess = discord.Embed(
    #     title=f"{client.user} is ready !",
    # )
    # await channel.send(embed=su_mess)
    await client.loop.create_task(status_task())

async def status_task():
    while True:
        await client.change_presence(
            status=discord.Status.online,
            activity=discord.Game(f'Bot under development, {bot_version} ⚠️'),
        )
        await asyncio.sleep(2)
        await client.change_presence(
            status=discord.Status.online,
            activity=discord.Game('Using Slash Commands [/]'),
        )
        await asyncio.sleep(2)


# Auto complete for bot reloader fuction
async def rl_autocomplete(interaction: discord.Interaction,
                         current: str) -> list[app_commands.Choice[str]]:
    return [
        app_commands.Choice(name=cog.split(".")[-1], value=cog)
        for cog in cogs
        if current.lower() in cog.lower()
    ]


@client.tree.command(name="reload", description="Reload Cogs")
@app_commands.autocomplete(cog=rl_autocomplete)
async def reload(interaction: discord.Interaction, cog: str):
    if cog not in cogs:
        await interaction.response.send_message(f'`{cog}` is not a valid cog.', ephemeral=True)
        return
    await client.reload_extension(cog)
    ms = f'RELOADED: `{cog.split(".")[-1]}`'
    await interaction.response.send_message(ms)
    print(ms)

if __name__ == "__main__":
    client.run(os.getenv('TOKEN'), reconnect=True) #type: ignore
