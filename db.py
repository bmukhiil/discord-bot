import discord
from discord.ext import commands
import yt_dlp
import asyncio
import os

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

queue = {}

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user.name}")

async def play_next(ctx):
    guild_id = ctx.guild.id
    if queue[guild_id]:
        url = queue[guild_id].pop(0)

        ydl_opts = {'format': 'bestaudio', 'noplaylist': True, 'quiet': True}
        ffmpeg_options = {'options': '-vn'}

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                audio_url = info['url']
                title = info.get('title', 'Unknown')
        except Exception as e:
            await ctx.send("Failed to extract audio from the URL.")
            print(f"[yt-dlp] {e}")
            return await play_next(ctx)  # Try next song

        source = await discord.FFmpegOpusAudio.from_probe(audio_url, **ffmpeg_options)
        vc = ctx.voice_client

        def after_playing(error):
            if error:
                print(f"[playback] {error}")
            fut = asyncio.run_coroutine_threadsafe(play_next(ctx), bot.loop)
            try:
                fut.result()
            except Exception as e:
                print(f"[queue error] {e}")

        vc.play(source, after=after_playing)
        await ctx.send(f"Now playing: {title}")
    else:
        await ctx.send("Queue is empty.")
        await ctx.voice_client.disconnect()

@bot.command()
async def play(ctx, url):
    if ctx.author.voice is None:
        await ctx.send("Join a voice channel first.")
        return

    voice_channel = ctx.author.voice.channel
    if ctx.voice_client is None:
        await voice_channel.connect()
    elif ctx.voice_client.channel != voice_channel:
        await ctx.voice_client.move_to(voice_channel)

    guild_id = ctx.guild.id
    if guild_id not in queue:
        queue[guild_id] = []

    if ctx.voice_client.is_playing():
        queue[guild_id].append(url)
        await ctx.send("Added to queue.")
    else:
        queue[guild_id].append(url)
        await play_next(ctx)

@bot.command()
async def queue_list(ctx):
    guild_id = ctx.guild.id
    if guild_id not in queue or not queue[guild_id]:
        await ctx.send("Queue is empty.")
    else:
        msg = "\n".join(f"{idx+1}. {url}" for idx, url in enumerate(queue[guild_id]))
        await ctx.send(f"Current Queue:\n{msg}")

@bot.command()
async def skip(ctx):
    if ctx.voice_client and ctx.voice_client.is_playing():
        ctx.voice_client.stop()
        await ctx.send("Skipped current track.")
    else:
        await ctx.send("Nothing is currently playing.")

@bot.command()
async def pause(ctx):
    if ctx.voice_client and ctx.voice_client.is_playing():
        ctx.voice_client.pause()
        await ctx.send("Playback paused.")
    else:
        await ctx.send("No audio is playing.")

@bot.command()
async def resume(ctx):
    if ctx.voice_client and ctx.voice_client.is_paused():
        ctx.voice_client.resume()
        await ctx.send("Playback resumed.")
    else:
        await ctx.send("No audio is paused.")

@bot.command()
async def stop(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        queue[ctx.guild.id] = []
        await ctx.send("Stopped and cleared the queue.")
    else:
        await ctx.send("I am not connected to a voice channel.")



token = os.getenv("DISCORD_BOT_TOKEN")
if not token:
    raise RuntimeError("DISCORD_BOT_TOKEN is required")

bot.run(token)
