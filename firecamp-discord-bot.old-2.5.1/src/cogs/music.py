import asyncio
import time
from contextlib import suppress

import discord
from discord import FFmpegPCMAudio, app_commands
from discord.ext import commands

from utils.music_api_client import MusicApiClient
from utils.queue import Queue
from utils.user_interface import MusicDashboardManager


SOUND_URL_REFRESH_AFTER_SECONDS = 55 * 60

class Music(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.api = MusicApiClient()
        self.dashboard = MusicDashboardManager(self)

        self.queues: dict[int, Queue] = {}
        self.play_locks: dict[int, asyncio.Lock] = {}
        self.fetch_tasks: dict[int, set[asyncio.Task]] = {}
        self.track_fetched_at: dict[int, float] = {}
        self.stopping_guilds: set[int] = set()

    def get_queue(self, guild_id: int) -> Queue:
        return self.queues.setdefault(guild_id, Queue())

    def get_play_lock(self, guild_id: int) -> asyncio.Lock:
        return self.play_locks.setdefault(guild_id, asyncio.Lock())

    def has_active_session(self, guild: discord.Guild) -> bool:
        queue = self.queues.get(guild.id)
        has_queue = queue is not None and len(queue) > 0
        has_voice = guild.voice_client is not None and guild.voice_client.is_connected() # type: ignore
        has_fetch = guild.id in self.fetch_tasks
        return has_queue or has_voice or has_fetch

    def mark_track_fetched(self, track: list):
        self.track_fetched_at[id(track)] = time.monotonic()

    def track_needs_refresh(self, track: list) -> bool:
        fetched_at = self.track_fetched_at.get(id(track))
        if fetched_at is None:
            return False
        return time.monotonic() - fetched_at >= SOUND_URL_REFRESH_AFTER_SECONDS

    async def refresh_track(self, track: list) -> list:
        fresh_track, stream = await self.api.fetch_first_track(track[1], None, None)

        with suppress(Exception):
            await stream.aclose()

        if fresh_track is None:
            raise RuntimeError(f"Could not refresh sound URL for: {track[0]}")

        self.mark_track_fetched(fresh_track)
        return fresh_track

    def register_fetch_task(self, guild_id: int, task: asyncio.Task):
        tasks = self.fetch_tasks.setdefault(guild_id, set())
        tasks.add(task)

        def cleanup(done_task: asyncio.Task):
            guild_tasks = self.fetch_tasks.get(guild_id)
            if guild_tasks is not None:
                guild_tasks.discard(done_task)
                if not guild_tasks:
                    self.fetch_tasks.pop(guild_id, None)

        task.add_done_callback(cleanup)

    def cancel_fetch_tasks(self, guild_id: int):
        for task in self.fetch_tasks.pop(guild_id, set()):
            task.cancel()

    def get_notification_channel(self, guild: discord.Guild) -> discord.TextChannel | None:
        mongo = getattr(self.client, "mongo", None)

        if mongo is None:
            return None

        try:
            data = mongo.get_guild_settings(guild.id)
        except Exception as e:
            print(f"Could not load bot channel from DB for guild {guild.id}: {e}")
            return None

        channel_id = (data or {}).get("bot_channel")

        if not channel_id:
            return None

        try:
            channel = guild.get_channel(int(channel_id))
        except (TypeError, ValueError):
            return None

        bot_member = guild.me

        if (
            isinstance(channel, discord.TextChannel)
            and bot_member is not None
            and channel.permissions_for(bot_member).send_messages
        ):
            return channel

        return None

    async def connect_to_voice(
        self,
        interaction: discord.Interaction,
        status_message: discord.Message,
    ) -> discord.VoiceClient | None:
        guild = interaction.guild

        if guild is None:
            await status_message.edit(content="This command can only be used inside a server.")
            return None

        if not interaction.user.voice or not interaction.user.voice.channel: # type: ignore
            await status_message.edit(content="You must be in a voice channel.")
            return None

        target_channel = interaction.user.voice.channel # type: ignore
        voice_client = guild.voice_client

        if voice_client and voice_client.is_connected(): # type: ignore
            if voice_client.channel.id != target_channel.id:
                await status_message.edit(
                    content=f"Moving to voice channel: **{target_channel.name}**"
                )
                await voice_client.move_to(target_channel) # type: ignore
            return voice_client # type: ignore

        if voice_client:
            with suppress(Exception):
                await voice_client.disconnect(force=True)

        await status_message.edit(
            content=f"Connecting to voice channel: **{target_channel.name}**"
        )

        try:
            return await target_channel.connect(
                timeout=20,
                reconnect=False,
                self_deaf=True,
                self_mute=False,
            )

        except discord.errors.ConnectionClosed as e:
            await status_message.edit(
                content=(
                    "Discord voice WebSocket closed during connection.\n"
                    f"Code: `{e.code}`\n"
                    "This is a Discord voice gateway/session issue, not the music API."
                )
            )
            return None

        except asyncio.TimeoutError:
            await status_message.edit(content="Timed out while connecting to Discord voice.")
            return None

        except Exception as e:
            await status_message.edit(
                content=f"Could not connect to voice channel: `{type(e).__name__}: {e}`"
            )
            return None

    async def continue_fetching_tracks(
        self,
        guild: discord.Guild,
        track_stream,
        status_message: discord.Message | None,
        current_count: int,
    ):
        queue = self.get_queue(guild.id)
        added_count = current_count

        try:
            async for track in track_stream:
                self.mark_track_fetched(track)
                queue.add(track)
                added_count += 1

                await self.dashboard.update(
                    guild=guild,
                    status=f"Receiving tracks... {added_count}",
                )

                voice_client = guild.voice_client
                if voice_client and voice_client.is_connected(): # type: ignore
                    if not voice_client.is_playing() and not voice_client.is_paused(): # type: ignore
                        await self.play_next(guild)

                if status_message and added_count % 5 == 0:
                    with suppress(Exception):
                        await status_message.edit(
                            content=f"Added **{added_count} tracks** to queue. Still receiving..."
                        )

            if status_message:
                with suppress(Exception):
                    await status_message.edit(
                        content=f"Added **{added_count} tracks** to queue."
                    )

            await self.dashboard.update(guild)

        except asyncio.CancelledError:
            with suppress(Exception):
                await track_stream.aclose()

        except Exception as e:
            print(f"Error while fetching remaining tracks: {e}")

            if status_message:
                with suppress(Exception):
                    await status_message.edit(content=f"Queue partially loaded. Error: {e}")

            await self.dashboard.update(guild, status="Queue partially loaded")

    async def play_next(self, guild: discord.Guild, error=None):
        if guild.id in self.stopping_guilds:
            return

        if error:
            print(f"Playback error: {error}")

        lock = self.get_play_lock(guild.id)

        async with lock:
            if guild.id in self.stopping_guilds:
                return

            voice_client = guild.voice_client

            if not voice_client or not voice_client.is_connected(): # type: ignore
                return

            queue = self.get_queue(guild.id)

            if len(queue) == 0:
                await self.dashboard.update(guild, status="Queue empty")
                return

            while True:
                next_track = next(queue)

                if next_track is None:
                    await self.dashboard.update(guild, status="Queue finished")
                    return

                if self.track_needs_refresh(next_track):
                    try:
                        fresh_track = await self.refresh_track(next_track)
                        queue[queue.now_playing] = fresh_track
                        next_track = fresh_track

                    except Exception as e:
                        print(f"Could not refresh track URL: {e}")
                        await self.dashboard.update(guild, status="Skipped expired track")
                        continue

                try:
                    source = FFmpegPCMAudio(
                        next_track[3],
                        before_options="-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
                        options="-vn",
                    )

                    def after_callback(playback_error, _guild=guild):
                        if _guild.id in self.stopping_guilds:
                            return

                        asyncio.run_coroutine_threadsafe(
                            self.play_next(_guild, playback_error),
                            self.client.loop,
                        )

                    voice_client.play(source, after=after_callback) # type: ignore
                    await self.dashboard.update(guild, status="Playing")
                    return

                except Exception as e:
                    print(f"Error playing next track: {e}")
                    await self.dashboard.update(
                        guild,
                        status=f"Playback error: {type(e).__name__}",
                    )
                    return

    async def handle_queue(self, interaction: discord.Interaction, ephemeral: bool = False):
        await self.dashboard.send_queue(interaction, ephemeral=ephemeral)

    async def handle_next(self, interaction: discord.Interaction):
        voice_client = interaction.guild.voice_client if interaction.guild else None

        if not voice_client or not voice_client.is_connected(): # type: ignore
            await interaction.response.send_message("Not connected to voice.", ephemeral=True)
            return

        if not voice_client.is_playing() and not voice_client.is_paused(): # type: ignore
            await interaction.response.send_message(
                "No music is currently playing.", ephemeral=True
            )
            return

        voice_client.stop() # type: ignore
        await interaction.response.send_message("Skipped to next track.")

    async def handle_previous(self, interaction: discord.Interaction):
        guild = interaction.guild

        if guild is None:
            await interaction.response.send_message(
                "This command can only be used inside a server.", ephemeral=True
            )
            return

        voice_client = guild.voice_client

        if not voice_client or not voice_client.is_connected(): # type: ignore 
            await interaction.response.send_message("Not connected to voice.", ephemeral=True)
            return

        queue = self.get_queue(guild.id)
        previous_track = queue.previous()

        if previous_track is None:
            await interaction.response.send_message("No previous track.", ephemeral=True)
            return

        if voice_client.is_playing() or voice_client.is_paused(): # type: ignore
            voice_client.stop() # type: ignore
        else:
            await self.play_next(guild)

        await interaction.response.send_message("Playing previous track.")

    async def handle_stop(self, interaction: discord.Interaction):
        guild = interaction.guild

        if guild is None:
            await interaction.response.send_message(
                "This command can only be used inside a server.", ephemeral=True
            )
            return

        voice_client = guild.voice_client

        self.stopping_guilds.add(guild.id)
        self.cancel_fetch_tasks(guild.id)

        if voice_client and voice_client.is_connected(): # type: ignore
            if voice_client.is_playing() or voice_client.is_paused(): # type: ignore
                voice_client.stop() # type: ignore
            await voice_client.disconnect(force=True)

        self.queues.pop(guild.id, None)
        self.play_locks.pop(guild.id, None)

        await self.dashboard.stop(guild)

        self.stopping_guilds.discard(guild.id)

        await interaction.response.send_message("Playback stopped and disconnected.")

    async def handle_shuffle(self, interaction: discord.Interaction):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This command can only be used inside a server.", ephemeral=True
            )
            return

        queue = self.get_queue(interaction.guild.id)

        if len(queue) <= 1:
            await interaction.response.send_message(
                "Not enough tracks to shuffle.", ephemeral=True
            )
            return

        queue.shuffle()
        await self.dashboard.update(interaction.guild, status="Queue shuffled")
        await interaction.response.send_message("Queue shuffled.")

    @commands.Cog.listener()
    async def on_voice_state_update(
        self,
        member: discord.Member,
        before: discord.VoiceState,
        after: discord.VoiceState,
    ):
        if member.id != self.client.user.id:
            return

        guild_id = member.guild.id

        if before.channel and not after.channel:
            self.cancel_fetch_tasks(guild_id)
            self.queues.pop(guild_id, None)
            self.play_locks.pop(guild_id, None)
            self.dashboard.clear(guild_id)
            self.stopping_guilds.discard(guild_id)

    @app_commands.command(name="play", description="Play a song or playlist from YouTube")
    async def play(
        self,
        interaction: discord.Interaction,
        query: str,
        start_index: int | None = None,
        end_index: int | None = None,
    ):
        await interaction.response.defer(ephemeral=True)

        if interaction.guild is None:
            await interaction.followup.send(
                "This command can only be used inside a server.", ephemeral=True
            )
            return

        if not interaction.user.voice: # type: ignore
            await interaction.followup.send("You must be in a voice channel.", ephemeral=True)
            return

        guild = interaction.guild
        bot_channel = self.get_notification_channel(guild)

        if bot_channel is None:
            await interaction.followup.send(
                "Bot channel is not configured or I cannot send messages there. "
                "Use `/setbotchannel` first.",
                ephemeral=True,
            )
            return

        queue = self.get_queue(guild.id)

        self.dashboard.bind_session_channel(
            guild=guild,
            channel=bot_channel,
            replace=True,
        )

        session_channel = self.dashboard.get_session_channel(
            guild,
            fallback=bot_channel,
        )

        await interaction.followup.send(
            f"Music request accepted in {bot_channel.mention}.",
            ephemeral=True,
        )

        status_message = await session_channel.send(
            "Checking music WebSocket API status...",
        )

        health = await self.api.health_check()

        if not health.ok:
            await status_message.edit(
                content=f"Music WebSocket API: Offline\nReason: {health.error}"
            )
            return

        await status_message.edit(
            content=f"Music WebSocket API: Online ({health.latency_ms:.0f} ms)"
        )

        try:
            request = self.api.resolve_request(query, start_index, end_index)
        except ValueError as e:
            await status_message.edit(content=str(e))
            return

        await status_message.edit(
            content=(
                f"Music WebSocket API: Online ({health.latency_ms:.0f} ms)\n"
                f"Fetching first track...\n"
                f"Type: `{request.source_type}`"
            )
        )

        try:
            first_track, track_stream = await self.api.fetch_first_track(
                request.url,
                request.start_index,
                request.end_index,
            )
        except Exception as e:
            await status_message.edit(content=f"Music API error: {e}")
            return

        if first_track is None:
            await status_message.edit(content="No tracks found.")
            return

        self.mark_track_fetched(first_track)
        queue.add(first_track)

        await self.dashboard.update(
            guild=guild,
            status="First track loaded",
            channel=session_channel,
        )

        voice_client = await self.connect_to_voice(interaction, status_message)

        if voice_client is None:
            with suppress(Exception):
                await track_stream.aclose()
            return

        await status_message.edit(
            content=(
                f"First track added: **{self.dashboard.safe_title(first_track)}**\n"
                "Receiving remaining tracks..."
            )
        )

        if not voice_client.is_playing() and not voice_client.is_paused():
            await self.play_next(guild)

        task = asyncio.create_task(
            self.continue_fetching_tracks(
                guild=guild,
                track_stream=track_stream,
                status_message=status_message,
                current_count=1,
            )
        )

        self.register_fetch_task(guild.id, task)

    # @app_commands.command(name="queue", description="Show the current music queue")
    async def show_queue(self, interaction: discord.Interaction):
        await self.handle_queue(interaction)

    # @app_commands.command(name="skip", description="Skip to the next track")
    async def skip(self, interaction: discord.Interaction):
        await self.handle_next(interaction)

    # @app_commands.command(name="previous", description="Play the previous track")
    async def previous(self, interaction: discord.Interaction):
        await self.handle_previous(interaction)

    # @app_commands.command(name="pause", description="Pause the current track")
    async def pause(self, interaction: discord.Interaction):
        voice_client = interaction.guild.voice_client if interaction.guild else None

        if not voice_client:
            await interaction.response.send_message("Not connected to voice.", ephemeral=True)
            return

        if voice_client.is_playing(): # type: ignore
            voice_client.pause() # type: ignore
            await self.dashboard.update(interaction.guild, status="Paused")
            await interaction.response.send_message("Playback paused.")
            return

        await interaction.response.send_message("No music is currently playing.", ephemeral=True)

    # @app_commands.command(name="resume", description="Resume the paused track")
    async def resume(self, interaction: discord.Interaction):
        voice_client = interaction.guild.voice_client if interaction.guild else None

        if not voice_client:
            await interaction.response.send_message("Not connected to voice.", ephemeral=True)
            return

        if voice_client.is_paused(): # type: ignore
            voice_client.resume() # type: ignore
            await self.dashboard.update(interaction.guild, status="Playing")
            await interaction.response.send_message("Playback resumed.")
            return

        await interaction.response.send_message("No music is paused.", ephemeral=True)

    # @app_commands.command(name="stop", description="Stop playback and disconnect from voice")
    async def stop(self, interaction: discord.Interaction):
        await self.handle_stop(interaction)

    # @app_commands.command(name="shuffle", description="Shuffle the remaining queue")
    async def shuffle(self, interaction: discord.Interaction):
        await self.handle_shuffle(interaction)

    # @app_commands.command(name="loop", description="Change loop mode")
    async def loop(self, interaction: discord.Interaction):
        await self.dashboard.send_loop_selector(interaction)

    # @app_commands.command(name="clearq", description="Clear the music queue")
    async def clearq(self, interaction: discord.Interaction):
        await self.dashboard.clear_queue(interaction)


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Music(client))
