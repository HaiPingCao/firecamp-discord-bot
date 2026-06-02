import asyncio
import os
import DiscordUtils
import discord
import pytube
from discord.ext import commands
from discord.utils import get
from youtube_dl import YoutubeDL

music = DiscordUtils.Music()


class b2music(commands.Cog):

    def __init__(self, client):
        self.client = client

    # music

    @commands.command()
    async def fp(self, ctx, url: str = None):
        YDL_OPTIONS = {'format': 'bestaudio/best', 'noplaylist': 'True'}
        FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
                          'options': '-vn'}
        voice = get(self.client.voice_clients, guild=ctx.guild)
        try:
            channel = ctx.message.author.voice.channel
        except AttributeError:
            await ctx.send('Join a voice channel to play')
            return None
        if not voice:
            await channel.connect()
            await ctx.send("Music/Audio will begin shortly, unless no URL provided.")
        voice = get(self.client.voice_clients, guild=ctx.guild)
        with YoutubeDL(YDL_OPTIONS) as ydl:
            info = ydl.extract_info(url, download=False)
            I_URL = info['formats'][0]['url']
            source = await discord.FFmpegOpusAudio.from_probe(I_URL, **FFMPEG_OPTIONS)
            voice.play(source)
            voice.is_playing()
        await ctx.send(f"Playing ")

    @commands.command()
    async def p(self, ctx, *song):
        if ctx.author.voice is None or ctx.author.voice.channel is None:
            await ctx.send("You aren't in a VC!")
            return
        print(song)  # debugging
        os.system("rm music.mp3")
        youtube = pytube.YouTube(str(song).strip("(,)'"))
        video = youtube.streams.filter(only_audio=True).first()
        await ctx.send("downloading")
        video.download(filename="music")
        await ctx.send("converting...")
        os.system("ffmpeg -i music.mp4 -map 0:a:0 -b:a 96k music.mp3")

        voice_channel = ctx.author.voice.channel
        vc = await voice_channel.connect()
        vc.play(discord.FFmpegPCMAudio('music.mp3'), after=lambda e: print('done', e))
        while vc.is_playing():
            await asyncio.sleep(1)
        await ctx.voice_client.disconnect()


async def setup(client):
    await client.add_cog(b2music(client))
    print("msb2.py loaded")
