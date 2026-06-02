import asyncio
import discord
from discord.ext import commands

guild = discord.Object(id=882898721912786964)


class BotCli(commands.Bot):
    def __init__(self,
                 initial_extensions=("cogs.Startup",
                                     "cogs.Message",
                                     "cogs.Music",
                                     "cogs.Server",
                                     "cogs.Music_re")):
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

@client.event
async def on_ready():
    await client.loop.create_task(status_task())
    print('Logged in as: "{0.user.name}" Bot user id: "{0.user.id}"'.format(client))


class ReloadCogs(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Startup", description="Reload Startup Cog"),
            discord.SelectOption(label="Message", description="Reload Message Cog"),
            discord.SelectOption(label="Music", description="Reload Music Cog"),
            discord.SelectOption(label="Server", description="Reload Server Cog"),
            discord.SelectOption(label="RewriteMusic", description="Reload ReMusic Cog")
        ]
        super().__init__(placeholder="Select Cog", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        if self.values[0] == "Startup":
            await interaction.response.send_message("Reloaded Startup Cog")
            await client.reload_extension("cogs.Startup")
            print("Cogs reloaded")
        if self.values[0] == "Message":
            await interaction.response.send_message("Reloaded Message Cog")
            await client.reload_extension("cogs.Message")
            print("Cogs reloaded")
        if self.values[0] == "Music":
            await interaction.response.send_message("Reloaded Music Cog")
            await client.reload_extension("cogs.Music_b")
            print("Cogs reloaded")
        if self.values[0] == "Server":
            await interaction.response.send_message("Reloaded Server Cog")
            await client.reload_extension("cogs.Server")
            print("Cogs reloaded")
        if self.values[0] == "RewriteMusic":
            await interaction.response.send_message("Reloaded ReMusic Cog")
            await client.reload_extension("cogs.Music_re")
            print("Cogs reloaded")


class ReloadC(discord.ui.View):
    def __init__(self):
        super().__init__()
        self.add_item(ReloadCogs())


@client.tree.command(name="rl", description="reload cogs")
async def reload(interaction: discord.Interaction):
    try:
        embed = discord.Embed(title="Reload Cogs", description="Cogs reloader", color=discord.Color.dark_green())
        await interaction.response.send_message(embed=embed, view=ReloadC())
    except Exception as e:
        embed = discord.Embed(title="Error", description=e, color=discord.Color.dark_red())
        print(e)
        await interaction.response.send_message(embed=embed)


async def status_task():
    while True:
        await client.change_presence(status=discord.Status.online, activity=discord.Game(f'Bot under construction ⚠️'))
        await asyncio.sleep(2)
        await client.change_presence(status=discord.Status.online, activity=discord.Game(f'Using Slash Commands'))
        await asyncio.sleep(2)
        # await client.change_presence(status=discord.Status.online, activity=discord.Game(f'-_-'))
        # await asyncio.sleep(2)


client.run('') # FIRECAMP