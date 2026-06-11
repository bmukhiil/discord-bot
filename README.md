# discord-bot

## Overview

This repo is a Discord music bot prototype built around voice-channel playback and a simple shared queue. Users can join a voice channel, submit a track URL, queue songs, skip, pause, resume, and stop playback from chat commands.

## Stack

- Python
- `discord.py`
- `yt-dlp`
- FFmpeg / Opus audio playback

## What I Built

- Voice-channel connection and movement logic
- URL-based audio extraction with `yt-dlp`
- Per-guild playback queue management
- Chat commands for play, queue, skip, pause, resume, and stop

## Why I Built It

This project was a good way to learn async Python, event-driven bot workflows, and the realities of audio playback in Discord rather than just building another text-command toy bot.

## Outcome

The repo is a working bot prototype and a solid proof-of-work example for Python automation and real-time command handling. I also sanitized the token flow so the bot now reads credentials from environment variables instead of hardcoding them in source.

## Run Locally

```bash
pip install -r requirements.txt
set DISCORD_BOT_TOKEN=your_token_here
python db.py
```
