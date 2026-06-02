import discord
from discord.ext import commands
from discord import app_commands
from discord import FFmpegPCMAudio, PCMVolumeTransformer

from utils.UserInterface import MusicControlView
# from utils.UI import MusicPanel
from utils.MusicCore import *

class Music(commands.Cog):
    def __init__(self, client):
        self.client = client
        self.voice_clients = {}
        self.music_core = YTDL()
        self.queue = Queue()

    @app_commands.command(name="panel", description="Show music control panel")
    async def panel(self, interaction: discord.Interaction):
        voice_client = interaction.guild.voice_client
        
        if not voice_client or not voice_client.is_connected():
            if not interaction.user.voice:
                return await interaction.response.send_message("❌ Join a voice channel first!", ephemeral=True)
            
            voice_client = await interaction.user.voice.channel.connect()
            self.voice_clients[interaction.guild.id] = voice_client
        
        view = MusicControlView(voice_client)
        await interaction.response.send_message("🎵 Music Control Panel", view=view)

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if member.id == self.client.user.id and not after.channel:
            if before.channel.guild.id in self.voice_clients:
                del self.voice_clients[before.channel.guild.id]


    @app_commands.command(name="play", description="Play music")
    async def play(self, interaction: discord.Interaction, url: str):
        try:
            await interaction.response.defer()
            if not interaction.user.voice:
                return await interaction.followup.send("❌ You must be in a voice channel!", ephemeral=True)

            channel = interaction.user.voice.channel
            guild = interaction.guild
            voice_cli = guild.voice_client

            if not voice_cli or not voice_cli.is_connected():
                voice_cli = await channel.connect()

            FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5','options': '-vn'}
            # Youtube DLP options to ignore to play all playlist
            options:dict = {
                'format': 'bestaudio/best',
                'no_warnings': True,
                'quiet': True,
                'verbose': False,
                'flat_list': True,
                'noplaylist': True,
                'abort_on_unavailable_fragments': True,
                'keepvideo': False,
                }
            
            music = self.music_core.fetch_info(url=url, option=options)
            sound = FFmpegPCMAudio(music[0][3], **FFMPEG_OPTIONS)
            music_info = discord.Embed(
                title=f"🎶 Playing **{music[0][0]}**",
                description=f"In **{channel.name}**",
                url=music[0][1]
                )
            
            music_info.set_thumbnail(url=music[0][4])
            await interaction.followup.send(embed=music_info)
            voice_cli.play(sound)
        except discord.ClientException as e:
            await interaction.followup.send(f"❌ Bot already connected to a voice channel!\nBot error`{e}`", ephemeral=True)
        except Exception as e:
            await interaction.followup.send(f"❌ Error: {str(e)}", ephemeral=True)

async def setup(client: commands.Bot) -> None:
    await client.add_cog(Music(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Music.py")
    except Exception as e:
        print(e)