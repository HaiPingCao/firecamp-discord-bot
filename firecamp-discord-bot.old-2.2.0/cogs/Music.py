import DiscordUtils
import discord
import yt_dlp as youtube_dl
from discord.ext import commands
from discord import app_commands

music = DiscordUtils.Music()


class Music(commands.Cog):

    def __init__(self, client):
        self.client = client
        self.is_playing = False
        self.ctx = None
        self.queue = []
        self.current_song = {}

    # music    
    @commands.command()
    async def leave(self, ctx):
        await ctx.voice_client.disconnect()

    @commands.command()
    async def join(self, ctx):
        await ctx.author.voice.channel.connect()

    @commands.command()
    async def play(self, ctx, *, url):
        player = music.get_player(guild_id=ctx.guild.id)
        if not player:
            player = music.create_player(ctx, ffmpeg_error_betterfix=True)
        if not ctx.voice_client.is_playing():
            await player.queue(url, search=True)
            song = await player.play()
            await ctx.send(f"Đang chơi /Playing: {song.name}")
            p_embed = discord.Embed(
                title="Đang chơi /Playing",
                description=song.name,
                url=song.url,
                color=0xea7035
            )
#            p_embed = discord.Embed(title="Ms bot", color=0xea7035)
#            p_embed.add_field(name="Đang chơi /Playing", value=song.name,url=song.url, inline=False)
            await ctx.send(embed=p_embed)
        else:
            song = await player.queue(url, search=True)
            await ctx.send(f"Queued {song.name}")
            p_embed = discord.Embed(title="Ms bot", color=0xea7035)
            p_embed.add_field(name="Queued", value=song.name, inline=False)
            await ctx.send(embed=p_embed)

    @commands.command()
    async def pause(self, ctx):
        player = music.get_player(guild_id=ctx.guild.id)
        song = await player.pause()
        await ctx.send(f"Paused {song.name}")
        p_embed = discord.Embed(title="Ms bot", color=0xea7035)
        p_embed.add_field(name="Paused", value=song.name, inline=False)
        await ctx.send(embed=p_embed)

    @commands.command()
    async def resume(self, ctx):
        player = music.get_player(guild_id=ctx.guild.id)
        song = await player.resume()
        await ctx.send(f"Resumed {song.name}")
        p_embed = discord.Embed(title="Ms bot", color=0xea7035)
        p_embed.add_field(name="Resumed", value=song.name, inline=False)
        await ctx.send(embed=p_embed)

    @commands.command()
    async def stop(self, ctx):
        player = music.get_player(guild_id=ctx.guild.id)
        await player.stop()
        await ctx.send("Stopped")
        p_embed = discord.Embed(title="Ms bot", color=0xea7035)
        p_embed.add_field(name="Stopped", value="", inline=False)
        await ctx.send(embed=p_embed)

    @commands.command()
    async def loop(self, ctx):
        player = music.get_player(guild_id=ctx.guild.id)
        song = await player.toggle_song_loop()
        if song.is_looping:
            await ctx.send(f"Enabled loop for {song.name}")
            p_embed: discord.Embed = discord.Embed(title="Ms bot", color=0xea7035)
            p_embed.add_field(name="Enabled loop for", value=song.name, inline=False)
            await ctx.send(embed=p_embed)
        else:
            await ctx.send(f"Disabled loop for {song.name}")
            Pembed = discord.Embed(title="Ms bot", color=0xea7035)
            Pembed.add_field(name="Disabled loop for", value=song.name, inline=False)
            await ctx.send(embed=Pembed)

    @commands.command()
    async def queue(self, ctx):
        player = music.get_player(guild_id=ctx.guild.id)
        listq = "".join([song.name for song in player.current_queue()])
        await ctx.send(f"{listq}")
        Pembed = discord.Embed(title="Ms bot", color=0xea7035)
        Pembed.add_field(name="Queue", value=listq, inline=False)
        await ctx.send(embed=Pembed)

    @commands.command()
    async def np(self, ctx):
        player = music.get_player(guild_id=ctx.guild.id)
        song = player.now_playing()
        await ctx.send(song.name)
        Pembed = discord.Embed(title="Ms bot", color=0xea7035)
        Pembed.add_field(name="Now playing", value=song.name, inline=False)
        await ctx.send(embed=Pembed)

    @commands.command()
    async def skip(self, ctx):
        player = music.get_player(guild_id=ctx.guild.id)
        data = await player.skip(force=True)
        if len(data) == 2:
            await ctx.send(f"Skipped from {data[0].name} to {data[1].name}")
        else:
            await ctx.send(f"Skipped {data[0].name}")

    @commands.command()
    async def volume(self, ctx, vol):
        player = music.get_player(guild_id=ctx.guild.id)
        song, volume = await player.change_volume(float(vol) / 100)
        await ctx.send(f"Changed volume for {song.name} to {volume * 100}%")
        Pembed = discord.Embed(title="Ms bot", color=0xea7035)
        Pembed.add_field(name="Changed volume to", value=volume * 100, inline=False)
        await ctx.send(embed=Pembed)

    @commands.command()
    async def remove(self, ctx, index):
        player = music.get_player(guild_id=ctx.guild.id)
        song = await player.remove_from_queue(int(index))
        await ctx.send(f"Removed {song.name} from queue")


async def setup(client: commands.Bot) -> None:
    await client.add_cog(Music(client))
    try:
        sync_c = await client.tree.sync()
        print(f"Synced {len(sync_c)} command(s) in Music_b.py")
    except Exception as e:
        print(e)
