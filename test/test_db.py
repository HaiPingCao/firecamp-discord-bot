from pymongo import MongoClient

MONGO_HOST = "localhost"
MONGO_PORT = 27017
MONGO_USER = "sa"
MONGO_PASS = "1"

mongo_uri = f"mongodb://{MONGO_USER}:{MONGO_PASS}@{MONGO_HOST}:{MONGO_PORT}/"
bot_db = MongoClient(host=mongo_uri, serverSelectionTimeoutMS=5000)

db = bot_db["firecamp_db"]
collection = db["bot_server_settings"]


bot_global_settings = {
    "_id": "",
    "bot_owner_id": "",
    
}

guild_settings = {
    "_id": "",
    "server_mod": [],
    "log_channel": "",
    "bot_channel": "",
}

result = collection.insert_one(guild_settings)

print(f"Inserted document with ID: {result.inserted_id}")
