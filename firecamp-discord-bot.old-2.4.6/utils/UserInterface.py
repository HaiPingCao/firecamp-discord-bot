import discord
from discord import ui

class MusicControlView(ui.View):
    def __init__(self, voice_client, info):
        super().__init__(timeout=None)
        self.voice_client = voice_client
        self.add_embed(info)
        self.add_buttons()

    def add_embed(self, info):
        title = info[0][0]
        url = info[0][1]
        thumbnail = info[0][4]
        
        music_info = discord.Embed(
            title=f"🎶 Playing **{title}**",
            # description=f"In **{channel.name}**",
            url=url
            )
        music_info.set_thumbnail(url=thumbnail)
    
    
    def add_buttons(self):
        controls = [
            ("⏮", "", "music_previous", discord.ButtonStyle.blurple),
            ("⏯", "", "music_playpause", discord.ButtonStyle.green),
            ("⏭", "", "music_next", discord.ButtonStyle.blurple),
            ("⏹", "Stop & Disconnect", "music_stop", discord.ButtonStyle.red),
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
            pass
            # await self.voice_client.previous()
        elif action == "playpause":
            await self.toggle_playback(interaction)
        elif action == "next":
            pass
            # await self.voice_client.next()
        elif action == "stop":
            await self.stop_playback(interaction)
        elif action == "volume":
            pass
            # await self.adjust_volume(interaction, -0.1)
        elif action == "suffle":
            pass
            # await self.shuffle(interaction)
        elif action == "queue":
            pass
            # await self.disconnect(interaction)

    async def toggle_playback(self, interaction):
        if self.voice_client.is_playing():
            self.voice_client.pause()
            await interaction.response.send_message("⏸ Playback paused", ephemeral=True)
        else:
            self.voice_client.resume()
            await interaction.response.send_message("▶ Playback resumed", ephemeral=True)

    async def stop_playback(self, interaction):
        if self.voice_client.is_connected():
            if self.voice_client.is_playing():
                self.voice_client.stop()
                await self.voice_client.disconnect()
                await interaction.response.send_message("Playback stopped & Disconnected from voice channel")
                self.stop()
            else:
                await interaction.response.send_message("❌ No music playing", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Not connected to voice", ephemeral=True)

    # async def adjust_volume(self, interaction, delta):
    #     if self.voice_client.source:
    #         self.voice_client.source.volume += delta
    #         await interaction.response.send_message(
    #             f"🔊 Volume set to {self.voice_client.source.volume:.0%}",
    #             ephemeral=True
    #         )
