import asyncio
import discord
import os
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

load_dotenv()
guild = discord.Object(id=882898721912786964)


class BotCli(commands.Bot):
    def __init__(self,
                 initial_extensions=("cogs.Message",
                                     "cogs.Server",
                                     "cogs.RoleBot",
                                     )):
        super().__init__(intents=discord.Intents.all(),
                         command_prefix=">")
        self.initial_extensions = initial_extensions
        self.synced = False

    async def setup_hook(self):
        for extension in self.initial_extensions:
            await self.load_extension(extension)


intents = discord.Intents.all()
client = BotCli()


# client.remove_command("help")
def IsMod():
    def check_Mod(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id in self.modlist:
            return True
    return commands.check(check_Mod)

@client.event
async def on_ready():
    await client.loop.create_task(status_task())
    print('Logged in as: "{0.user.name}" Bot user id: "{0.user.id}"'.format(client))


@client.event
async def on_command_error(ctx, error):
    print(error)
    

@client.event
async def on_ready():
    print(f'Discord.py version {discord.__version__} is ready! ')
    print(f"//-> {client.user} is online!")
    channel = client.get_channel(1317909770522333196)
    su_mess = discord.Embed(
        title=f"{client.user} is ready !",
    )
    await channel.send(embed=su_mess)


async def status_task():
    while True:
        await client.change_presence(
            status=discord.Status.online,
            activity=discord.Game('Bot under development ⚠️'),
        )
        await asyncio.sleep(2)
        await client.change_presence(
            status=discord.Status.online,
            activity=discord.Game('Using Slash Commands [/]'),
        )
        await asyncio.sleep(2)


async def rl_autocomplete(interaction: discord.Interaction, 
                         current: str) -> list[app_commands.Choice[str]]:
    appl = []
    for cgs in ["Message", "Server", "Tools"]:
        if current.lower() in cgs.lower():
            appl.append(app_commands.Choice(name=cgs, value=cgs))
    return appl

@client.tree.command(name="reload", description="Reload Cogs")
@app_commands.autocomplete(cog=rl_autocomplete)
async def reload(interaction: discord.Interaction, cog:str):
    if cog == "Message":
        ms = 'RELOADED: `Message`'
        await client.reload_extension("cogs.Message")
        await interaction.response.send_message(ms)
        print(ms)
    if cog == "Server":
        ms = 'RELOADED: `Server`'
        await client.reload_extension("cogs.Server")
        await interaction.response.send_message(ms)
        print(ms)
    if cog == "Tools":
        ms = 'RELOADED: `Tools`'
        await client.reload_extension("cogs.Tools")
        await interaction.response.send_message(ms)
        print(ms)

if __name__ == "__main__":
    client.run(os.getenv('TOKEN'), reconnect=True)
