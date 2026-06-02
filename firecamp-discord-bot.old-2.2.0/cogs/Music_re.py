import DiscordUtils
import discord
from yt_dlp import YoutubeDL

from pytube import YouTube
from discord.ext import commands
from discord.ui import View
from discord.utils import get
from discord import app_commands

music = DiscordUtils.Music()

class MusicRemake(commands.Cog):

    def __init__(self, client):
        self.client = client
        self.is_playing = False
        self.ctx = None
        self.queue = []
        self.current_song = {}

    class Panel(View):
        def __init__(self):
            super().__init__()

        @discord.ui.button(label="Join VC", style=discord.ButtonStyle.green, custom_id="join_vc")
        async def join(self, interaction: discord.Interaction, button: discord.ui.Button):
            label = "Join VC"
            channel = interaction.user.voice.channel
            await channel.connect()
            await interaction.response.send_message("Joined !")

        @discord.ui.button(label="Leave VC", style=discord.ButtonStyle.red, custom_id="leave_vc")
        async def leave(self, interaction: discord.Interaction, button: discord.ui.Button):
            label = "Leave VC"
            channel = interaction.user.voice.channel
            await channel.guild.voice_client.disconnect()
            await interaction.response.send_message("Leaved !")


    @app_commands.command(description="Play a song")
    async def play(self, interaction: discord.Interaction, url: str):
        options = {
            'format': 'bestaudio/best',
            'noplaylist': 'True',
            'quiet': 'True',
            'nowarnning': 'True',
            "external_downloader_args": ['-loglevel', 'panic'],
        }
        ffmpeg_options = {
            'options': '-vn',
            'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
        }
        user_voice = interaction.user.voice
        try:
            if not user_voice:
                channel = interaction.user.voice.channel
                await channel.connect()
                return  
            with YoutubeDL(options) as ydl:
                await interaction.response.defer(thinking=False)
                
                info = ydl.extract_info(url, download=False)
                player = discord.FFmpegPCMAudio(info['url'], **ffmpeg_options)
                guild = interaction.guild
                
                pyt_info = YouTube(url)
                thumn = pyt_info.thumbnail_url
                
                ul_time = info["upload_date"]
                ul_date = ul_time[6:8] + "-" + ul_time[4:6] + "-" + ul_time[0:4]
                
                embed = discord.Embed(
                    title=f"FIRECAMP Music Player/ thumnail: {thumn}",
                    description=f"Playing: {info['title']} \nUpload Date: {ul_date} View Count: {info["view_count"]}",
                    url=info['webpage_url'], 
                    color=0x3375FF
                    )
                
                guild.voice_client.play(player)
                await interaction.followup.send(embed=embed, view=self.Panel())
                
        except Exception as e:
            await interaction.channel.send(f"Error: {e}")


async def setup(client: commands.Bot) -> None:
    await client.add_cog(MusicRemake(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Music_re.py")
    except Exception as e:
        print(e)
