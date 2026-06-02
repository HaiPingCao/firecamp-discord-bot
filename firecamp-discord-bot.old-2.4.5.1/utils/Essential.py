import discord
from discord.ext import commands
import json

def IsMod():
    def check_mod(interaction: discord.Interaction) -> bool:
        gid = interaction.guild.id
        with open('./data/DB.json', 'r') as f:
            data = json.load(f)
            modlist = data[str(gid)]["modlist"]
        for m_id in modlist:
            if interaction.user.id == int(m_id):
                return True
    return commands.check(check_mod)

def IsBotOwner(interaction: discord.Integration) -> bool:
    def check_owner():
        if interaction.user.id == "":
            return True
    return commands.check(check_owner)
    