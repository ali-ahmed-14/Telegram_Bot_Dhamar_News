import json
import os
from telethon import TelegramClient

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = json.load(f)

API_ID = int(config["api_id"])
API_HASH = str(config["api_hash"])

client = TelegramClient("date_checker_session", API_ID, API_HASH)


async def main():
    dialogs = await client.get_dialogs()

    for d in dialogs:
        print(d.id, d.name)


if __name__ == "__main__":
    with client:
        client.loop.run_until_complete(main())
