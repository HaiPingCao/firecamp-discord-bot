import yt_dlp
import DiscordUtils
from cogs.utils.options import opts
import discord
from discord.ui import View
from discord.ext import commands
from discord import app_commands, FFmpegPCMAudio, Interaction, PCMVolumeTransformer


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
            super().__init__(timeout=0)
            self.add_item(discord.ui.Button(label="Leave VC @", style=discord.ButtonStyle.red, custom_id="leave_vc"))
            

        # @discord.ui.button(label="Join VC", style=discord.ButtonStyle.green, custom_id="join_vc")
        # async def join(self, interaction: discord.Interaction, button: discord.ui.Button):
        #     label = "Join VC"
        #     channel = interaction.user.voice.channel
        #     await channel.connect()
        #     await interaction.response.send_message("Joined !")

        # @discord.ui.button(label="Leave VC", style=discord.ButtonStyle.red, custom_id="leave_vc")
        # async def leave(self, interaction: discord.Interaction, button: discord.ui.Button):
        #     label = "Leave VC"
        #     channel = interaction.user.voice.channel
        #     await channel.guild.voice_client.disconnect()
        #     await interaction.response.send_message("Leaved !")


    @app_commands.command(description="Play a song")
    async def play(self, interaction: discord.Interaction, url: str):
        try:
            await interaction.response.defer(thinking=True)
            
            user_voice = interaction.user.voice
            voice_channel = user_voice.channel
            voice_client = interaction.guild.voice_client
            FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5','options': '-vn'}
            # Check if user is connected to voice
            if not user_voice:
                await interaction.followup.send(content="You are not connected to a voice channel!")
                return
            # Join VC
            if voice_client is None or voice_client.channel != voice_channel:
                await voice_channel.connect()
            await interaction.followup.send(content="Connected !", view=self.Panel())
            # Get music information
            
            
            # pf = pafy.new(url)
            # audio = pf.audiostreams
            # best = pf.getbestaudio()
            # s_url = best.url
            
            
            options = opts(mode=2, playlist=False, debug=False)
            
            with yt_dlp.YoutubeDL(options) as info:
                info_dict = info.extract_info(url, download=False)
            video_title = info_dict.get('title', None)
            webpage_url = info_dict.get('webpage_url', None)
            # duration = info_dict.get('duration', None)
            s_url = next(
                (f['url'] for f in info_dict['formats'] 
                if f['ext'] in ['m4a', 'webm'] and f.get('vcodec') == 'none'),  # Check that there is no video track
                None  # Default to None if no match is found
            )
            # await interaction.response.defer(thinking=True)
            
            # Discord Player
            source = FFmpegPCMAudio(s_url, **FFMPEG_OPTIONS)
            voice_client.play(source)
            
            
            # # DiscordUtils.Music()
            # player = music.get_player(guild_id=interaction.guild.id)
            # if not player: player = music.create_player(interaction, ffmpeg_error_betterfix=True)
            # if not voice_client.is_playing():
            #     await player.queue(webpage_url, search=True)  # Search for the song if it's a YouTube link
            #     song = await player.play()  # Play the song if it's the first one
            #     await interaction.followup.send(f"Now playing: {video_title}", view=self.Panel())
            # else:
            #     song = await player.queue(url, search=True)  # Queue the song
            #     await interaction.followup.send(f"Added to queue: {video_title}")
            
            
            # await interaction.followup.send(f"Now playing: {title}", view=self.Panel())

        except Exception as e:
            print(e)
            # await interaction.followup.send(content=e)
            await interaction.channel.send(f"Error: {e}")


async def setup(client: commands.Bot) -> None:
    await client.add_cog(MusicRemake(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Music_re.py")
    except Exception as e:
        print(e)
