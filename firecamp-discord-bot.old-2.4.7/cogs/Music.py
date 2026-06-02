import discord
from discord.ext import commands
from discord import app_commands
from discord import FFmpegPCMAudio, PCMVolumeTransformer

import asyncio

from utils.user_interface import MusicControlView
from utils.music_core import *

class Music(commands.Cog):
    def __init__(self, client):
        self.client = client
        self.voice_clients = {}
        self.music_core = YTDL()
        self.queues = {}  # Guild ID -> Queue instance

    def get_queue(self, guild_id):
        """Get or create queue for a guild"""
        if guild_id not in self.queues:
            self.queues[guild_id] = Queue()
        return self.queues[guild_id]

    @app_commands.command(name="panel", description="Show music control panel")
    async def panel(self, interaction: discord.Interaction):
        voice_client = interaction.guild.voice_client
        
        if not voice_client or not voice_client.is_connected():
            if not interaction.user.voice:
                return await interaction.response.send_message("❌ Join a voice channel first!", ephemeral=True)
            
            # Force a clean connection
            voice_client = await interaction.user.voice.channel.connect()
            self.voice_clients[interaction.guild.id] = voice_client
            
            # This is the key line to prevent mute
            await interaction.guild.change_voice_state(channel=voice_client.channel, self_mute=False, self_deaf=False)
        
        current_track = queue.nowplaying() if queue.now_playing >= 0 else None
        view = MusicControlView(voice_client, queue, current_track)
        await interaction.response.send_message("🎵 Music Control Panel", view=view)

    async def play_next(self, guild, error=None):
        if error:
            print(f"Playback error: {error}")
        
        voice_client = guild.voice_client
        queue = self.get_queue(guild.id)
        
        try:
            next_track = next(queue)
            if next_track is None:
                return  # No more tracks to play

            FFMPEG_OPTIONS = {
                'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
                'options': '-vn'
            }
            
            sound = FFmpegPCMAudio(next_track[3], **FFMPEG_OPTIONS)
            def after_callback(e):
                import asyncio
                asyncio.run_coroutine_threadsafe(self.play_next(guild, e), self.client.loop)
            voice_client.play(sound, after=after_callback)
            
            # Update control panel with new track
            channel = self.get_notification_channel(guild)
            if channel:
                embed = discord.Embed(
                    title=f"🎶 Now Playing: {next_track[0]}",
                    url=next_track[1]
                )
                embed.set_thumbnail(url=next_track[4])
                await channel.send(embed=embed)
                
        except Exception as e:
            print(f"Error playing next track: {e}")

    def get_notification_channel(self, guild):
        """Get the best text channel for notifications"""
        # Try to find the channel where music commands are used
        if guild.system_channel and guild.system_channel.permissions_for(guild.me).send_messages:
            return guild.system_channel
        return None

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        # Only handle bot's voice state changes
        if member.id != self.client.user.id:
            return
            
        # If bot was disconnected
        if before.channel and not after.channel:
            guild_id = before.channel.guild.id
            if guild_id in self.voice_clients:
                del self.voice_clients[guild_id]
            if guild_id in self.queues:
                del self.queues[guild_id]
        # If bot moved channels
        elif before.channel and after.channel and before.channel != after.channel:
            # Recreate voice client to clear mute state
            await asyncio.sleep(0.5)
            if after.channel.guild.voice_client:
                await after.channel.guild.voice_client.disconnect()
                await asyncio.sleep(0.5)
                self.voice_clients[after.channel.guild.id] = await after.channel.connect()

    @app_commands.command(name="play", description="Play music")
    async def play(self, interaction: discord.Interaction, query: str):
        try:
            await interaction.response.defer()
            if not interaction.user.voice:
                return await interaction.followup.send("❌ You must be in a voice channel!", ephemeral=True)

            channel = interaction.user.voice.channel
            guild = interaction.guild
            voice_client = guild.voice_client

            if not voice_client or not voice_client.is_connected():
                voice_client = await channel.connect()
                self.voice_clients[guild.id] = voice_client
                # Prevent mute state
                await guild.change_voice_state(channel=voice_client.channel, self_mute=False, self_deaf=False)
                
        except Exception as e:
            await interaction.followup.send(f"❌ Error: {str(e)}", ephemeral=True)
            print(f"Play error: {e}")

    @app_commands.command(name="queue", description="Show current queue")
    async def show_queue(self, interaction: discord.Interaction):
        queue = self.get_queue(interaction.guild.id)
        if len(queue) == 0:
            return await interaction.response.send_message("❌ Queue is empty!", ephemeral=True)
        
        embed = discord.Embed(title="🎵 Music Queue", color=discord.Color.blue())
        
        # Show next 10 tracks
        for i, track in enumerate(queue.queue()[:10], 1):
            embed.add_field(
                name=f"{i}. {track[0]}",
                value=f"[Link]({track[1]}) | Duration: {track[2]}s",
                inline=False
            )
        
        if len(queue) > 10:
            embed.set_footer(text=f"And {len(queue) - 10} more tracks...")
            
        await interaction.response.send_message(embed=embed)

async def setup(client: commands.Bot) -> None:
    await client.add_cog(Music(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Music.py")
    except Exception as e:
        print(e)