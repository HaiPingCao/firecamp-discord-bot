FROM python:3.14.5-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt
RUN apt-get update && \
    apt-get install -y ffmpeg && \
    rm -rf /var/lib/apt/lists/*
COPY src /app

ENV TOKEN=""
ENV MONGO_HOST="mongo_db"
ENV MONGO_PORT=27017
ENV MONGO_USERNAME="sa"
ENV MONGO_PASSWORD="1"
ENV MONGO_DB_NAME="firecamp_db"
ENV MONGO_COLLECTION_NAME="bot_server_settings"
ENV MUSIC_API_WS_URL="ws://yt-link-extractor-server:8000/ws/music"

CMD ["python", "main.py"]
