import discord

class MusicControlPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        # self.ButtonPanel()

    @discord.ui.button(label="⏮", style=discord.ButtonStyle.primary, custom_id="previous")
    async def previous(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await interaction.followup.send("Previous song")

    @discord.ui.button(label="⏯", style=discord.ButtonStyle.primary, custom_id="pause")
    async def pause(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await interaction.followup.send("Music paused")

    @discord.ui.button(label="⏭", style=discord.ButtonStyle.primary, custom_id="next")
    async def next(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await interaction.followup.send("Next song")

    @discord.ui.button(label="⏹", style=discord.ButtonStyle.primary, custom_id="stop")
    async def stop(self, interaction: discord.Interaction, button: discord.ui.Button):
        voice_cli = interaction.guild.voice_client
        await interaction.response.defer()
        if voice_cli and voice_cli.is_connected():
            await voice_cli.disconnect()
            await interaction.followup.send("Music stopped")
            for child in self.children:
                child.disabled = True
            await interaction.edit_original_response(view=self)
        else:
            await interaction.followup.send("Music is not playing")

    @discord.ui.button(label="🔊", style=discord.ButtonStyle.primary, custom_id="volume")
    async def volume(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await interaction.followup.send("volume")

    @discord.ui.button(label="📒 Queue", style=discord.ButtonStyle.primary, custom_id="queue")
    async def queue(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await interaction.followup.send("Queue")

    @discord.ui.button(label="🔄 Refresh", style=discord.ButtonStyle.primary, custom_id="Refresh")
    async def refresh(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        await interaction.followup.send(view=self)


    # def ButtonPanel(self):
    #     panel = [
    #         discord.ui.Button(),
    #         discord.ui.Button(label="⏯", style=discord.ButtonStyle.primary, custom_id="pause"),
    #         discord.ui.Button(label="⏭", style=discord.ButtonStyle.primary, custom_id="next"),
    #         discord.ui.Button(label="🔊", style=discord.ButtonStyle.primary, custom_id="volume"),
    #         discord.ui.Button(label="📃 Queue", style=discord.ButtonStyle.primary, custom_id="queue"),
    #         discord.ui.Button(label="🔃 Refresh", style=discord.ButtonStyle.primary, custom_id="Refresh")
    #     ]
    #     panel[0].callback = ""
    #     panel[1].callback = ""
    #     panel[2].callback = ""
    #     panel[3].callback = ""
    #     panel[4].callback = ""
    #     panel[5].callback = self.ButtonPanel()
    #     for button in panel:
    #         self.add_item(button)
    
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