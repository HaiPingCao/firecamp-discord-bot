import discord
from discord.ext import commands
from discord import app_commands, ui
from discord import FFmpegPCMAudio, PCMVolumeTransformer
import asyncio
from utils.MusicCore import YTSource, Queue

class MusicControlView(ui.View):
    def __init__(self, voice_client, info, music_cog):
        super().__init__(timeout=None)
        self.voice_client = voice_client
        self.music_cog = music_cog
        self.add_embed(info)
        self.add_buttons()

    def add_embed(self, info):
        title = info[0][0]
        url = info[0][1]
        thumbnail = info[0][4]
        
        self.embed = discord.Embed(
            title=f"🎶 Playing **{title}**",
            url=url,
            color=discord.Color.blurple()
        )
        self.embed.set_thumbnail(url=thumbnail)
    
    def add_buttons(self):
        controls = [
            ("⏮", "", "music_previous", discord.ButtonStyle.blurple),
            ("⏯", "", "music_playpause", discord.ButtonStyle.green),
            ("⏭", "", "music_next", discord.ButtonStyle.blurple),
            ("⏹", "Stop", "music_stop", discord.ButtonStyle.red),
            ("🔊", "Volume", "music_volume", discord.ButtonStyle.blurple),
            ("🔀", "Shuffle", "music_shuffle", discord.ButtonStyle.blurple),
            ("📒", "Queue", "music_queue", discord.ButtonStyle.blurple),
        ]
        
        for emoji, label, custom_id, style in controls:
            btn = ui.Button(emoji=emoji, label=label, custom_id=custom_id, style=style)
            btn.callback = self.handle_interaction
            self.add_item(btn)

    async def handle_interaction(self, interaction: discord.Interaction):
        action = interaction.data["custom_id"].split("_")[1]
        
        if action == "previous":
            await self.music_cog.previous_track(interaction)
        elif action == "playpause":
            await self.toggle_playback(interaction)
        elif action == "next":
            await self.music_cog.skip_track(interaction)
        elif action == "stop":
            await self.stop_playback(interaction)
        elif action == "volume":
            await self.music_cog.adjust_volume(interaction)
        elif action == "shuffle":
            await self.music_cog.shuffle_queue(interaction)
        elif action == "queue":
            await self.music_cog.show_queue(interaction)

    async def toggle_playback(self, interaction):
        if self.voice_client.is_playing():
            self.voice_client.pause()
            await interaction.response.send_message("⏸ Playback paused", ephemeral=True)
        elif self.voice_client.is_paused():
            self.voice_client.resume()
            await interaction.response.send_message("▶ Playback resumed", ephemeral=True)
        else:
            await interaction.response.send_message("❌ No music is playing", ephemeral=True)

    async def stop_playback(self, interaction):
        if self.voice_client.is_connected():
            if self.voice_client.is_playing() or self.voice_client.is_paused():
                self.voice_client.stop()
                await self.voice_client.disconnect()
                await interaction.response.send_message("⏹ Playback stopped and disconnected")
            else:
                await interaction.response.send_message("❌ No music is playing", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Not connected to voice", ephemeral=True)

class Music(commands.Cog):
    def __init__(self, client):
        self.client = client
        self.voice_clients = {}  # Guild ID: VoiceClient
        self.queues = {}  # Guild ID: Queue
        self.now_playing = {}  # Guild ID: Current track info
        self.music_core = YTSource()
        self.FFMPEG_OPTIONS = {
            'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
            'options': '-vn'
        }
        self.YTDL_OPTIONS = {
            'format': 'bestaudio/best',
            'no_warnings': True,
            'quiet': True,
            'noplaylist': False,
            'extract_flat': False
        }

    async def ensure_voice(self, interaction: discord.Interaction):
        """Ensure bot is in voice channel with user."""
        voice_client = self.voice_clients.get(interaction.guild.id)
        
        if not interaction.user.voice:
            await interaction.response.send_message("❌ Join a voice channel first!", ephemeral=True)
            return False
        
        if not voice_client:
            voice_client = await interaction.user.voice.channel.connect()
            self.voice_clients[interaction.guild.id] = voice_client
            return True
        
        if voice_client.channel != interaction.user.voice.channel:
            await interaction.response.send_message("❌ I'm already in another voice channel!", ephemeral=True)
            return False
        
        return True

    async def play_next(self, guild_id):
        """Play the next song in the queue."""
        queue = self.queues.get(guild_id)
        voice_client = self.voice_clients.get(guild_id)
        
        if not queue or not voice_client:
            return

        next_track = next(queue)
        if not next_track:
            # No more songs in queue
            await voice_client.disconnect()
            del self.voice_clients[guild_id]
            del self.queues[guild_id]
            del self.now_playing[guild_id]
            return

        self.now_playing[guild_id] = next_track
        title, url, duration, sound_url, thumbnail = next_track
        
        # Create audio source with volume control
        source = FFmpegPCMAudio(sound_url, **self.FFMPEG_OPTIONS)
        source = PCMVolumeTransformer(source, volume=0.7)
        
        def after_playing(error):
            if error:
                print(f'Player error: {error}')
            asyncio.run_coroutine_threadsafe(self.play_next(guild_id), self.client.loop)
        
        voice_client.play(source, after=after_playing)
        
        # Send music control interface
        channel = voice_client.channel
        if channel:
            view = MusicControlView(voice_client, [next_track], self)
            embed = discord.Embed(
                title=f"🎶 Now Playing: {title}",
                url=url,
                color=discord.Color.blurple()
            )
            embed.set_thumbnail(url=thumbnail)
            await channel.send(embed=embed, view=view)

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        """Handle voice state changes for cleanup."""
        if member.id == self.client.user.id and not after.channel:
            guild_id = before.channel.guild.id
            if guild_id in self.voice_clients:
                del self.voice_clients[guild_id]
            if guild_id in self.queues:
                del self.queues[guild_id]
            if guild_id in self.now_playing:
                del self.now_playing[guild_id]

    @app_commands.command(name="play", description="Play music from YouTube")
    async def play(self, interaction: discord.Interaction, query: str):
        """Play a song or add it to the queue."""
        if not await self.ensure_voice(interaction):
            return

        await interaction.response.defer()
        
        # Get or create queue for this guild
        queue = self.queues.get(interaction.guild.id)
        if not queue:
            queue = Queue()
            self.queues[interaction.guild.id] = queue

        # Fetch track info
        try:
            info = self.music_core.fetch_info(url=query, option=self.YTDL_OPTIONS)
            if not info:
                await interaction.followup.send("❌ Couldn't find that song.", ephemeral=True)
                return
        except Exception as e:
            await interaction.followup.send(f"❌ Error fetching song: {str(e)}", ephemeral=True)
            return

        # Add to queue
        added_songs = queue.add(info)
        voice_client = self.voice_clients[interaction.guild.id]
        
        if not voice_client.is_playing():
            await self.play_next(interaction.guild.id)
            await interaction.followup.send(f"🎶 Now playing: **{added_songs[0][0]}**")
        else:
            await interaction.followup.send(f"🎵 Added to queue: **{added_songs[0][0]}**")

    async def skip_track(self, interaction: discord.Interaction):
        """Skip the current song."""
        voice_client = self.voice_clients.get(interaction.guild.id)
        if not voice_client or not voice_client.is_playing():
            await interaction.response.send_message("❌ No music is playing.", ephemeral=True)
            return

        voice_client.stop()
        await interaction.response.send_message("⏭ Skipped current song.")

    async def previous_track(self, interaction: discord.Interaction):
        """Go back to the previous song."""
        queue = self.queues.get(interaction.guild.id)
        if not queue:
            await interaction.response.send_message("❌ No queue exists.", ephemeral=True)
            return

        previous_track = queue.previous()
        if not previous_track:
            await interaction.response.send_message("❌ No previous track available.", ephemeral=True)
            return

        voice_client = self.voice_clients[interaction.guild.id]
        voice_client.stop()
        await interaction.response.send_message("⏮ Playing previous track")

    @app_commands.command(name="queue", description="Show the current queue")
    async def show_queue(self, interaction: discord.Interaction):
        """Display the current queue."""
        queue = self.queues.get(interaction.guild.id)
        if not queue or len(queue) == 0:
            await interaction.response.send_message("❌ The queue is empty.", ephemeral=True)
            return

        embed = discord.Embed(title="🎵 Music Queue", color=discord.Color.blurple())
        
        # Current track
        current_track = queue.nowplaying()
        embed.add_field(
            name="Now Playing",
            value=f"[{current_track[0]}]({current_track[1]})",
            inline=False
        )
        
        # Upcoming tracks
        upcoming = queue.queue()
        if upcoming:
            queue_list = "\n".join(
                f"{i+1}. [{track[0]}]({track[1]})" 
                for i, track in enumerate(upcoming[:10])
            )
            embed.add_field(
                name="Up Next",
                value=queue_list if queue_list else "No more tracks in queue",
                inline=False
            )
        
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="shuffle", description="Shuffle the queue")
    async def shuffle_queue(self, interaction: discord.Interaction):
        """Shuffle the current queue."""
        queue = self.queues.get(interaction.guild.id)
        if not queue or len(queue) < 2:
            await interaction.response.send_message("❌ Not enough songs in queue to shuffle.", ephemeral=True)
            return

        queue.shuffle()
        await interaction.response.send_message("🔀 Queue shuffled!")

    @app_commands.command(name="stop", description="Stop playback and clear the queue")
    async def stop_playback(self, interaction: discord.Interaction):
        """Stop playback and clear the queue."""
        voice_client = self.voice_clients.get(interaction.guild.id)
        if not voice_client or not voice_client.is_connected():
            await interaction.response.send_message("❌ Not currently in a voice channel.", ephemeral=True)
            return

        if interaction.guild.id in self.queues:
            del self.queues[interaction.guild.id]
        if interaction.guild.id in self.now_playing:
            del self.now_playing[interaction.guild.id]

        voice_client.stop()
        await voice_client.disconnect()
        del self.voice_clients[interaction.guild.id]
        
        await interaction.response.send_message("⏹ Playback stopped and queue cleared.")

    async def adjust_volume(self, interaction: discord.Interaction):
        """Adjust the playback volume."""
        voice_client = self.voice_clients.get(interaction.guild.id)
        if not voice_client or not voice_client.is_playing():
            await interaction.response.send_message("❌ No music is playing.", ephemeral=True)
            return

        # Create a modal for volume adjustment
        class VolumeModal(ui.Modal, title="Adjust Volume"):
            volume = ui.TextInput(label="Volume (0-100)", placeholder="Enter volume level")

            async def on_submit(self, interaction: discord.Interaction):
                try:
                    vol = max(0, min(100, int(self.volume.value))) / 100
                    voice_client.source.volume = vol
                    await interaction.response.send_message(
                        f"🔊 Volume set to {int(vol*100)}%",
                        ephemeral=True
                    )
                except ValueError:
                    await interaction.response.send_message(
                        "❌ Please enter a valid number between 0 and 100",
                        ephemeral=True
                    )

        await interaction.response.send_modal(VolumeModal())

async def setup(client: commands.Bot) -> None:
    await client.add_cog(Music(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Music.py")
    except Exception as e:
        print(e)