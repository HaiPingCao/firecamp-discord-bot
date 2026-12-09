# firecamp-discord-bot

## The bot is currently under maintenance. Most of the features are unavailable. 

A Discord bot written in Python with discord.py

`IMPORTANT`: Docker image of [python-youtube-downloader-core](https://github.com/HaiPingCao/python-youtube-downloader-core) is required

Docker build image

```
docker build --no-cache -t firecamp-bot .
docker run -d --name fct firecamp-bot
```

`.env` variable

```
MONGO_USER=
MONGO_PASSWORD=
DISCORD_TOKEN=
```

Docker run

```
docker compose up
# docker compose up -d
```
