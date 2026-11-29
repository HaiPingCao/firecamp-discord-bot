# firecamp-discord-bot

## The bot codebase is currently being rewritten.

A discord bot written in python with discord.py

`IMPORTANT`: docker image of [python-youtube-downloader-core](https://github.com/HaiPingCao/python-youtube-downloader-core) is required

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
