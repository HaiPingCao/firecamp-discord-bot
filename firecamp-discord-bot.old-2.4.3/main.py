import asyncio
import discord
import os
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
import json

load_dotenv()
# guild = discord.Object(id=882898721912786964)


class BotCli(commands.Bot):
    def __init__(self,
                 initial_extensions=("cogs.Message",
                                     "cogs.Server",
                                     "cogs.RoleBot",
                                     "cogs.Music",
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
        gid = interaction.guild.id
        with open('./data/DB.json', 'r') as f:
            data = json.load(f)
            modlist = data[str(gid)]["modlist"]
        for m_id in modlist:
            if interaction.user.id == int(m_id):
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


@client.event
async def on_guild_join(guild):
    default_guild_data = {
        "modlist": [str(guild.owner.id)],
        "color": {
            "accent": "2ECC71",
            "admin": "313338",
            "error": "992D22"
        },
        "bot_log_channel_id": ""
    }
    
    for filename in os.listdir('./data/'):
        if filename.endswith('.json'):
            with open(f"./data/{filename}", "r") as f:
                data = json.load(f)
            
            # Add the new guild with the complete structure
            data[str(guild.id)] = default_guild_data
            
            with open(f"./data/{filename}", "w") as f:
                json.dump(data, f, indent=4)
                
# @client.event
# async def on_command_error(ctx, error):
#     """Global error handler for all commands"""
#     if hasattr(ctx.command, 'on_error'):
#         return  # Don't interfere with custom command error handlers

#     error = getattr(error, 'original', error)

#     # Handle specific errors
#     if isinstance(error, commands.CommandNotFound):
#         return  # Ignore unknown commands
    
#     elif isinstance(error, commands.MissingRequiredArgument):
#         await ctx.send(f"❌ Missing required argument: `{error.param.name}`")
    
#     elif isinstance(error, commands.MissingPermissions):
#         await ctx.send("❌ You don't have permission to use this command!")
    
#     elif isinstance(error, commands.BotMissingPermissions):
#         await ctx.send("❌ I don't have the required permissions to execute this command!")
    
#     else:
#         # Log unexpected errors
#         print(f"Unhandled error in {ctx.command}: {error}")
#         await ctx.send("❌ An unexpected error occurred. Please try again later.")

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
    for cgs in ["Message", "Server", "RoleBot", "Music"]:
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
    if cog == "RoleBot":
        ms = 'RELOADED: `RoleBot`'
        await client.reload_extension("cogs.RoleBot")
        await interaction.response.send_message(ms)
        print(ms)
    if cog == "Music":
        ms = 'RELOADED: `Music`'
        await client.reload_extension("cogs.Music")
        await interaction.response.send_message(ms)
        print(ms)

if __name__ == "__main__":
    client.run(os.getenv('TOKEN'), reconnect=True)
