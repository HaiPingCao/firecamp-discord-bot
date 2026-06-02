import asyncio
import json
import os
import discord
from discord.ext import commands
import datetime


# prefix
def get_prefix(client, message):
    with open('prefixes.json', 'r') as f:
        prefixes = json.load(f)
    return prefixes[str(message.guild.id)]


intents = discord.Intents.all()

client = commands.Bot(intents=intents, command_prefix=get_prefix, self_bot=True, strip_after_prefix=True)
tree = discord.app_commands.CommandTree(client)
client.remove_command("help")


@client.event
async def on_guild_join(guild):
    with open('prefixes.json', 'r') as f:
        prefixes = json.load(f)

    prefixes[str(guild.id)] = '!'

    with open('prefixes.json', 'w') as f:
        json.dump(prefixes, f, indent=4)


@client.event
async def on_guild_remove(guild):
    with open('prefixes.json', 'r') as f:
        prefixes = json.load(f)

    prefixes.pop(str(guild.id))

    with open('prefixes.json', 'w') as f:
        json.dump(prefixes, f, indent=4)


@client.command(pass_context=True)
@commands.has_permissions(administrator=True)
async def changeprefix(ctx, prefix):
    with open('prefixes.json', 'r') as f:
        prefixes = json.load(f)

    prefixes[str(ctx.guild.id)] = prefix
    with open('prefixes.json', 'w') as f:
        json.dump(prefixes, f, indent=4)

    await ctx.send(f'Prefix changed to: {prefix}')


# cogs
# @client.command()
# async def load(extension):
#     await client.load_extension(f'cogs.{extension}')


# @client.command()
# async def unload(extension):
#     await client.unload_extension(f'cogs.{extension}')


async def load_extension():
    for filename in os.listdir('./cogs'):
        if filename.endswith('.py'):
            await client.load_extension(f'cogs.{filename[:-3]}')


def get_date():
    dat = datetime.datetime.now()
    d = dat.strftime("%d/%m/%Y")
    return d


def get_time():
    dat = datetime.datetime.now()
    d = dat.strftime("%X")
    return d


def get_prc_prefix(message):
    with open('prefixes.json', 'r') as f:
        prefixes = json.load(f)
    return prefixes[str(message.guild.id)]


async def status_task():
    while True:
        await client.change_presence(status=discord.Status.online, activity=discord.Game(f'Defaut prefix: !'))
        await asyncio.sleep(1)
        await client.change_presence(status=discord.Status.online, activity=discord.Game(f'Bay gio: {get_time()}'))
        await asyncio.sleep(1)
        await client.change_presence(status=discord.Status.online, activity=discord.Game(f'Hom nay: {get_date()}'))
        await asyncio.sleep(1)


@client.event
async def on_ready():
    await load_extension()
    client.loop.create_task(status_task())
    print('Logged in as: {0.user.name} Bots user id: {0.user.id}'.format(client))


client.run("OTU0MzA2NTM0MTk4ODk4NzI5.Gv15GF.7O5kbiK2Yi10JgFvuOEZLYWfu3cpPA9ST20dzA")
# ███████╗██╗██████╗░███████╗░█████╗░░█████╗░███╗░░░███╗██████╗░
# ██╔════╝██║██╔══██╗██╔════╝██╔══██╗██╔══██╗████╗░████║██╔══██╗
# █████╗░░██║██████╔╝█████╗░░██║░░╚═╝███████║██╔████╔██║██████╔╝
# ██╔══╝░░██║██╔══██╗██╔══╝░░██║░░██╗██╔══██║██║╚██╔╝██║██╔═══╝░
# ██║░░░░░██║██║░░██║███████╗╚█████╔╝██║░░██║██║░╚═╝░██║██║░░░░░
# ╚═╝░░░░░╚═╝╚═╝░░╚═╝╚══════╝░╚════╝░╚═╝░░╚═╝╚═╝░░░░░╚═╝╚═╝░░░░░
