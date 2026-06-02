import discord
from discord.ext import commands
from discord import app_commands
from discord import FFmpegPCMAudio, PCMVolumeTransformer

from main import IsMod
from utils.MusicCore import Info

class Music(commands.Cog):
    def __init__(self, client):
        self.client = client

    class MusicPanel(discord.ui.View):
        def __init__(self, loop: int, Title, Voice, Url):
            super().__init__(timeout=None)
            loop_mode = [
                discord.SelectOption(label="Loop: Off", value="0"),
                discord.SelectOption(label="Loop: All", value="1"),
                discord.SelectOption(label="Loop: Current", value="2"),
            ]
            self.add_item(discord.embeds.Embed(
                title=f"🎶 Playing **{Title}**",
                description=f"In **{Voice}**",
                url=Url
                ))
            
            self.add_item(discord.ui.Button(emoji="⏮", style=discord.ButtonStyle.primary, custom_id="previous"))
            self.add_item(discord.ui.Button(emoji="⏯", style=discord.ButtonStyle.primary, custom_id="pause"))
            self.add_item(discord.ui.Button(emoji="⏭", style=discord.ButtonStyle.primary, custom_id="next"))
            self.add_item(discord.ui.Button(emoji="⏹", style=discord.ButtonStyle.primary, custom_id="stop"))
            self.add_item(discord.ui.Button(emoji="🔊", label="Volume", row = 2, style=discord.ButtonStyle.primary, custom_id="volume"))
            self.add_item(discord.ui.Button(emoji="🔀", label="Shuffle", row = 2, style=discord.ButtonStyle.primary, custom_id="shuffle"))
            self.add_item(discord.ui.Button(emoji="📒", label="Queue", row = 2, style=discord.ButtonStyle.primary, custom_id="queue"))
            self.add_item(discord.ui.Button(emoji="🔄", label="Reload", row = 2, style=discord.ButtonStyle.primary, custom_id="Refresh"))

            loop_mode[loop].default = True
            self.add_item(discord.ui.Select(
                placeholder="Choose a loop mode",
                options=loop_mode, 
                custom_id="loop",
                row=3,
                ))
    @app_commands.command(name="play", description="Play music")
    async def play(self, interaction: discord.Interaction, url: str):
        try:
            await interaction.response.defer()
            if not interaction.user.voice:
                return await interaction.followup.send("❌ You must be in a voice channel!", ephemeral=True)
            
            channel = interaction.user.voice.channel
            guild = interaction.guild
            FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5','options': '-vn'}
            
            await channel.connect()
            music_core = Info(url=url)
            sound = FFmpegPCMAudio(music_core[0][3], **FFMPEG_OPTIONS)
            thumbnail = music_core[0][4]
            # print(thumbnail)
            # print(sound)
            # music_info = discord.Embed(
            #     title=f"🎶 Playing **{music_core[0][0]}**",
            #     description=f"In **{channel.name}**",
            #     url=music_core[0][1]
            #     )
            # music_info.set_thumbnail(url=thumbnail)
            # await interaction.followup.send(embed=music_info, view=self.MusicControlPanel())
            await interaction.followup.send(view=self.MusicPanel(loop=0, Title=music_core[0][0], Voice=channel.name, Url=music_core[0][1]))
            guild.voice_client.play(sound)
        except discord.ClientException as e:
            await interaction.followup.send(f"❌ Already connected to a voice channel!", ephemeral=True)
        # except Exception as e:
        #     await interaction.followup.send(f"❌ Error: {str(e)}", ephemeral=True)


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Music(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Music.py ")
    except Exception as e:
        print(e)