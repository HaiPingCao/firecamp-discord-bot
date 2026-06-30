from typing import Any

import discord
from discord import ui


LOOP_MODES = ["Off", "Loop One", "Loop All"]


class MusicDashboardManager:
    def __init__(self, music_cog: Any):
        self.music_cog = music_cog
        self.messages: dict[int, discord.Message] = {}
        self.views: dict[int, "MusicControlView"] = {}
        self.session_channels: dict[int, discord.abc.Messageable] = {}

    def bind_session_channel(
        self,
        guild: discord.Guild,
        channel: discord.abc.Messageable,
        replace: bool = False,
    ):
        if replace or guild.id not in self.session_channels:
            self.session_channels[guild.id] = channel

    def get_session_channel(
        self,
        guild: discord.Guild,
        fallback: discord.abc.Messageable | None = None,
    ):
        return (
            self.session_channels.get(guild.id)
            or fallback
            or self.music_cog.get_notification_channel(guild)
        )

    def clear(self, guild_id: int):
        self.messages.pop(guild_id, None)
        self.session_channels.pop(guild_id, None)

        view = self.views.pop(guild_id, None)

        if view:
            view.stop()

    @staticmethod
    def safe_title(track, fallback: str = "Unknown track") -> str:
        if isinstance(track, (list, tuple)) and len(track) >= 1 and track[0]:
            return str(track[0])

        return fallback

    @staticmethod
    def safe_url(track) -> str | None:
        if isinstance(track, (list, tuple)) and len(track) >= 2 and track[1]:
            return str(track[1])

        return None

    @staticmethod
    def safe_thumbnail(track) -> str | None:
        if isinstance(track, (list, tuple)) and len(track) >= 5 and track[4]:
            return str(track[4])

        return None

    @staticmethod
    def safe_duration(track) -> str:
        if not isinstance(track, (list, tuple)) or len(track) < 3:
            return "Unknown"

        try:
            minutes, seconds = divmod(int(track[2] or 0), 60)
            return f"{minutes}:{seconds:02d}"

        except Exception:
            return "Unknown"

    @staticmethod
    def trim_text(value: str, limit: int = 80) -> str:
        if len(value) <= limit:
            return value

        return value[: limit - 3] + "..."

    def playback_status(
        self,
        guild: discord.Guild,
        override: str | None = None,
    ) -> str:
        if override:
            return override

        voice_client = guild.voice_client

        if voice_client and voice_client.is_playing():  # type: ignore
            return "Playing"

        if voice_client and voice_client.is_paused():  # type: ignore
            return "Paused"

        if voice_client and voice_client.is_connected():  # type: ignore
            return "Connected"

        return "Disconnected"

    def build_dashboard_embed(
        self,
        guild: discord.Guild,
        status: str | None = None,
    ) -> discord.Embed:
        queue = self.music_cog.get_queue(guild.id)
        current = queue.nowplaying()
        next_track = queue.first_upcoming()

        loop_name = LOOP_MODES[queue.loop] if 0 <= queue.loop < len(LOOP_MODES) else str(queue.loop)

        embed = discord.Embed(
            title="Music Dashboard",
            color=discord.Color.blurple(),
        )

        embed.add_field(
            name="Status",
            value=self.playback_status(guild, status),
            inline=True,
        )
        embed.add_field(
            name="Loop",
            value=loop_name,
            inline=True,
        )
        embed.add_field(
            name="Tracks",
            value=str(len(queue)),
            inline=True,
        )

        if current:
            title = self.safe_title(current)
            url = self.safe_url(current)
            thumbnail = self.safe_thumbnail(current)

            embed.description = (
                f"Now playing:\n**[{title}]({url})**"
                if url
                else f"Now playing:\n**{title}**"
            )

            if thumbnail:
                embed.set_thumbnail(url=thumbnail)

            embed.add_field(
                name="Duration",
                value=self.safe_duration(current),
                inline=True,
            )

        else:
            embed.description = "No track is currently playing."

        if next_track:
            upcoming = self.trim_text(self.safe_title(next_track), 80)
        elif guild.id in self.music_cog.fetch_tasks:
            upcoming = "Receiving more tracks..."
        else:
            upcoming = "No upcoming tracks."

        embed.add_field(
            name="Up Next",
            value=upcoming,
            inline=True,
        )

        embed.add_field(
            name="Queue",
            value=f"Remaining: {queue.remaining_count()}\nIndex: {queue.now_playing}",
            inline=True,
        )

        return embed

    def build_queue_embed(self, guild: discord.Guild) -> discord.Embed:
        queue = self.music_cog.get_queue(guild.id)
        current = queue.nowplaying()

        embed = discord.Embed(
            title="Music Queue",
            color=discord.Color.blurple(),
        )

        if len(queue) == 0:
            embed.description = "Queue is empty."
            return embed

        if current:
            title = self.safe_title(current)
            url = self.safe_url(current)

            embed.add_field(
                name="Now Playing",
                value=f"**[{title}]({url})**" if url else f"**{title}**",
                inline=False,
            )

        upcoming = queue.upcoming(limit=10)

        if upcoming:
            lines = [
                f"{i}. **{self.trim_text(self.safe_title(track), 70)}** | {self.safe_duration(track)}"
                for i, track in enumerate(upcoming, 1)
            ]

            embed.add_field(
                name="Up Next",
                value="\n".join(lines),
                inline=False,
            )

        embed.set_footer(text=f"Total: {len(queue)} tracks")
        return embed

    def build_stopped_embed(self) -> discord.Embed:
        return discord.Embed(
            title="Music Dashboard",
            description="Playback stopped.",
            color=discord.Color.red(),
        )

    def _make_view(
        self,
        guild_id: int,
        voice_client: discord.VoiceClient | None,
    ) -> "MusicControlView":
        old_view = self.views.pop(guild_id, None)

        if old_view:
            old_view.stop()

        view = MusicControlView(
            music_cog=self.music_cog,
            dashboard=self,
            guild_id=guild_id,
            voice_client=voice_client,
        )
        self.views[guild_id] = view

        return view

    async def create(
        self,
        guild: discord.Guild,
        channel: discord.abc.Messageable | None = None,
        status: str | None = None,
    ):
        target_channel = self.get_session_channel(guild, fallback=channel)

        if target_channel is None:
            return None

        view = self._make_view(guild.id, guild.voice_client)  # type: ignore

        message = await target_channel.send(
            embed=self.build_dashboard_embed(guild, status),
            view=view,
        )

        self.messages[guild.id] = message
        return message

    async def update(
        self,
        guild: discord.Guild,
        status: str | None = None,
        channel: discord.abc.Messageable | None = None,
    ):
        view = self._make_view(guild.id, guild.voice_client)  # type: ignore
        message = self.messages.get(guild.id)

        if message is None:
            return await self.create(guild, channel, status)

        try:
            await message.edit(
                embed=self.build_dashboard_embed(guild, status),
                view=view,
            )
            return message

        except discord.NotFound:
            return await self.create(guild, channel, status)

        except discord.Forbidden:
            return None

        except Exception as e:
            print(f"Error updating music dashboard: {e}")
            return None

    async def stop(self, guild: discord.Guild):
        message = self.messages.pop(guild.id, None)
        view = self.views.pop(guild.id, None)

        if view:
            view.stop()

        if message:
            try:
                await message.edit(
                    embed=self.build_stopped_embed(),
                    view=None,
                )
            except Exception:
                pass

        self.session_channels.pop(guild.id, None)

    async def send_queue(
        self,
        interaction: discord.Interaction,
        ephemeral: bool = False,
    ):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This command can only be used inside a server.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            embed=self.build_queue_embed(interaction.guild),
            ephemeral=ephemeral,
        )

    async def send_loop_selector(self, interaction: discord.Interaction):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This control can only be used inside a server.",
                ephemeral=True,
            )
            return

        queue = self.music_cog.get_queue(interaction.guild.id)
        current_loop = LOOP_MODES[queue.loop] if 0 <= queue.loop < len(LOOP_MODES) else str(queue.loop)

        await interaction.response.send_message(
            content=f"Current loop mode: **{current_loop}**\nSelect a new loop mode:",
            view=LoopModeSelectView(
                music_cog=self.music_cog,
                dashboard=self,
                guild_id=interaction.guild.id,
            ),
            ephemeral=True,
        )

    async def clear_queue(self, interaction: discord.Interaction):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This control can only be used inside a server.",
                ephemeral=True,
            )
            return

        guild = interaction.guild
        queue = self.music_cog.get_queue(guild.id)

        self.music_cog.cancel_fetch_tasks(guild.id)

        removed_count = queue.clear_upcoming()

        await self.update(guild, status="Queue cleared")

        await interaction.response.send_message(
            f"Cleared {removed_count} upcoming track(s).",
            ephemeral=True,
        )


_BUTTON_ACTIONS = {
    "music_previous": "previous",
    "music_playpause": "playpause",
    "music_next": "next",
    "music_stop": "stop",
    "music_shuffle": "shuffle",
    "music_loop": "loop",
    "music_queue": "queue",
    "music_clearq": "clearq",
    "music_refresh": "refresh",
}


class LoopModeSelect(ui.Select):
    def __init__(
        self,
        music_cog: Any,
        dashboard: MusicDashboardManager,
        guild_id: int,
    ):
        self.music_cog = music_cog
        self.dashboard = dashboard
        self.guild_id = guild_id

        options = [
            discord.SelectOption(
                label="Off",
                value="0",
                description="Disable loop mode.",
            ),
            discord.SelectOption(
                label="Loop One",
                value="1",
                description="Repeat the current track.",
            ),
            discord.SelectOption(
                label="Loop All",
                value="2",
                description="Repeat the full queue.",
            ),
        ]

        super().__init__(
            placeholder="Choose loop mode",
            min_values=1,
            max_values=1,
            options=options,
        )

    async def callback(self, interaction: discord.Interaction):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This control can only be used inside a server.",
                ephemeral=True,
            )
            return

        mode = int(self.values[0])
        queue = self.music_cog.get_queue(interaction.guild.id)
        queue.loop = mode

        await self.dashboard.update(interaction.guild)

        await interaction.response.edit_message(
            content=f"Loop mode set to **{LOOP_MODES[mode]}**.",
            view=None,
        )


class LoopModeSelectView(ui.View):
    def __init__(
        self,
        music_cog: Any,
        dashboard: MusicDashboardManager,
        guild_id: int,
    ):
        super().__init__(timeout=60)

        self.add_item(
            LoopModeSelect(
                music_cog=music_cog,
                dashboard=dashboard,
                guild_id=guild_id,
            )
        )


class MusicControlView(ui.View):
    def __init__(
        self,
        music_cog: Any,
        dashboard: MusicDashboardManager,
        guild_id: int,
        voice_client: discord.VoiceClient | None,
    ):
        super().__init__(timeout=None)

        self.music_cog = music_cog
        self.dashboard = dashboard
        self.guild_id = guild_id
        self.voice_client = voice_client

        self._add_buttons()

    def _add_buttons(self):
        controls = [
            ("⏮", "", "music_previous", discord.ButtonStyle.blurple, 0),
            ("⏯", "", "music_playpause", discord.ButtonStyle.green, 0),
            ("⏭", "", "music_next", discord.ButtonStyle.blurple, 0),
            ("⏹", "Stop", "music_stop", discord.ButtonStyle.red, 0),
            ("🔀", "Shuffle", "music_shuffle", discord.ButtonStyle.blurple, 1),
            ("🔁", "Loop", "music_loop", discord.ButtonStyle.blurple, 1),
            ("📜", "Queue", "music_queue", discord.ButtonStyle.blurple, 1),
            ("🧹", "Clear Queue", "music_clearq", discord.ButtonStyle.red, 1),
            ("🔄", "Refresh", "music_refresh", discord.ButtonStyle.gray, 1),
        ]

        for emoji, label, custom_id, style, row in controls:
            button = ui.Button(
                emoji=emoji,
                label=label,
                custom_id=custom_id,
                style=style,
                row=row,
            )
            button.callback = self.handle_interaction
            self.add_item(button)

    async def handle_interaction(self, interaction: discord.Interaction):
        if interaction.guild is None:
            await interaction.response.send_message(
                "This control can only be used inside a server.",
                ephemeral=True,
            )
            return

        custom_id = interaction.data.get("custom_id", "")
        action = _BUTTON_ACTIONS.get(custom_id)

        if action is None:
            await interaction.response.send_message("Unknown action.", ephemeral=True)
            return

        if action == "previous":
            await self.music_cog.handle_previous(interaction)
            await self.dashboard.update(interaction.guild)

        elif action == "playpause":
            await self._handle_playpause(interaction)
            await self.dashboard.update(interaction.guild)

        elif action == "next":
            await self.music_cog.handle_next(interaction)
            await self.dashboard.update(interaction.guild)

        elif action == "stop":
            await self.music_cog.handle_stop(interaction)

        elif action == "shuffle":
            await self.music_cog.handle_shuffle(interaction)
            await self.dashboard.update(interaction.guild)

        elif action == "loop":
            await self.dashboard.send_loop_selector(interaction)

        elif action == "queue":
            await self.dashboard.send_queue(interaction, ephemeral=True)

        elif action == "clearq":
            await self.dashboard.clear_queue(interaction)

        elif action == "refresh":
            await interaction.response.send_message(
                "Dashboard refreshed.",
                ephemeral=True,
            )
            await self.dashboard.update(interaction.guild)

    async def _handle_playpause(self, interaction: discord.Interaction):
        voice_client = interaction.guild.voice_client if interaction.guild else None

        if not voice_client or not voice_client.is_connected():  # type: ignore
            await interaction.response.send_message(
                "Not connected to voice.",
                ephemeral=True,
            )
            return

        if voice_client.is_playing():  # type: ignore
            voice_client.pause()  # type: ignore
            await interaction.response.send_message(
                "Playback paused.",
                ephemeral=True,
            )
            return

        if voice_client.is_paused():  # type: ignore
            voice_client.resume()  # type: ignore
            await interaction.response.send_message(
                "Playback resumed.",
                ephemeral=True,
            )
            return

        await interaction.response.send_message(
            "No music is currently playing.",
            ephemeral=True,
        )