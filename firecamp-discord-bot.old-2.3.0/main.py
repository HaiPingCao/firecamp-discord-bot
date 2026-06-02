import asyncio
import discord
import os
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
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


class CogsReloader(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Startup", description="Reload Startup"),
            discord.SelectOption(label="Message", description="Reload Message"),
            discord.SelectOption(label="Music", description="Reload Music"),
            discord.SelectOption(label="Server", description="Reload Server"),
            discord.SelectOption(label="RewriteMusic", description="Reload ReMusic")
        ]
        super().__init__(placeholder="Select Cog", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        if self.values[0] == "Startup":
            ms = 'Cog: Startup - RELOADED'
            await client.reload_extension("cogs.Startup")
            await interaction.response.send_message(ms)
            print(ms)
        if self.values[0] == "Message":
            ms = 'Cog: Message - RELOADED'
            await client.reload_extension("cogs.Message")
            await interaction.response.send_message(ms)
            print(ms)
        if self.values[0] == "Music":
            ms = 'Cog: Music - RELOADED'
            await client.reload_extension("cogs.Music_b")
            await interaction.response.send_message(ms)
            print(ms)
        if self.values[0] == "Server":
            ms = 'Cog: Server - RELOADED'
            await client.reload_extension("cogs.Server")
            await interaction.response.send_message(ms)
            print(ms)
        if self.values[0] == "RewriteMusic":
            ms = 'Cog: RewriteMusic - RELOADED'
            await client.reload_extension("cogs.Music_re")
            await interaction.response.send_message(ms)
            print(ms)


class ReloadCog(discord.ui.View):
    def __init__(self):
        super().__init__()
        self.add_item(CogsReloader())


@client.tree.command(name="reload", description="reload cogs")
async def reload(interaction: discord.Interaction):
    try:
        embed = discord.Embed(title="Reload Cogs", description="Cogs reloader", color=discord.Color.dark_green())
        await interaction.response.send_message(embed=embed, view=ReloadCog())
    except Exception as e:
        embed = discord.Embed(title="Error", description=e, color=discord.Color.dark_red())
        print(e)
        await interaction.response.send_message(embed=embed)


async def status_task():
    while True:
        await client.change_presence(
            status=discord.Status.online,
            activity=discord.Game('Bot under development ⚠️'),
        )
        await asyncio.sleep(2)
        await client.change_presence(
            status=discord.Status.online,
            activity=discord.Game('Using Slash Commands'),
        )
        await asyncio.sleep(2)


# client.run('') # FIRECAMP
# client.run('OTkyMDYzMjgzNTcxOTk0NzI0.GbYwLZ.nwMlGGltawsOimIewsqqetyB2I6EC_rlPUkb3Y') # 101 Problem
# client.run('MTI4NjMzNTM4MzQ3MDA4NDE4OQ.GUhYN7.vBeqOE4RA_dMaOxoylfy1eMLlqtRwaSJCfWnNg') # TestApp
# client.run('MTI4NjM2MTY2NjI5MTg5NjMyMA.GSS1h3.E_M4WaKhFHfxjQAjzpIdko3YZvJURJlYHDhen4') # TestApp2

if __name__ == "__main__":
    client.run(os.getenv('TOKEN'), reconnect=True)

# git clone https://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@github.com/HaiPingCao/DiscordPy.git
# git pull https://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@github.com/HaiPingCao/DiscordPy.git
# git clone https://github.com/HaiPingCao/DiscordPy.git