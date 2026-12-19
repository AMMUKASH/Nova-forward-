import os
from typing import Dict, List

BOT_TOKEN: str = os.getenv("BOT_TOKEN", "9269963263:AAHgF02aYg3cwFqi75YETqucta1jDvc98HM")
BOT_USERNAME: str = os.getenv("BOT_USERNAME", "NovaForwdbot")

API_ID: int = int(os.getenv("API_ID", "33295292"))
API_HASH: str = os.getenv("API_HASH", "30b8feaf998eebd94ae1853550fed543")

OWNER_ID: int = int(os.getenv("OWNER_ID", "8724182918"))
OWNER_USERNAME: str = os.getenv("OWNER_USERNAME", "CoderNova")
LOG_GROUP_ID: int = int(os.getenv("LOG_GROUP_ID", "-1003947649552"))

START_IMAGE: str = os.getenv("START_IMAGE", "https://files.catbox.moe/473kng.png")
OWNER_URL: str = os.getenv("OWNER_URL", "https://t.me/CoderNova")
UPDATES_URL: str = os.getenv("UPDATES_URL", "https://t.me/NovaBot_Update")
SUPPORT_URL: str = os.getenv("SUPPORT_URL", "https://t.me/+C7gu3hgdX3ljNTZh")

FSUB_CHANNELS: List[Dict[str, str]] = [
    {"username": "Novas_Store", "title": "ɴᴏᴠᴀs sᴛᴏʀᴇ", "url": "https://t.me/Novas_Store"},
    {"username": "Nova_coder", "title": "ɴᴏᴠᴀ ᴄᴏᴅᴇʀ", "url": "https://t.me/Nova_coder"},
    {"username": "NovaBot_Update", "title": "ɴᴏᴠᴀ ᴜᴘᴅᴀᴛᴇ", "url": "https://t.me/NovaBot_Update"},
]

# Sirf numeric -100... channel IDs daalo (log group automatically excluded rahega)
SEED_ADMIN_CHANNELS: Dict[str, str] = {}

DEFAULT_REACTIONS: List[str] = ["👍", "👎", "💗", "🥵", "😅"]

PORT: int = int(os.getenv("PORT", "10000"))
HOST: str = "0.0.0.0"

STYLE_MAP: Dict[str, str] = {
    "red": "danger",
    "danger": "danger",
    "blue": "primary",
    "primary": "primary",
    "green": "success",
    "success": "success",
    "pink": "primary",
}

VALID_BUTTON_STYLES = {"danger", "primary", "success"}
STATE_FILE: str = os.getenv("STATE_FILE", "bot_state.json")

# MongoDB Atlas persistence
MONGO_URI: str = os.getenv(
    "MONGO_URI",
    "mongodb+srv://gyt31202_db_user:B3WGTyQXfiu4N17D@nova.xrm7mhz.mongodb.net/nova_bot?retryWrites=true&w=majority",
)
MONGO_DB_NAME: str = os.getenv("MONGO_DB_NAME", "nova_bot")
MONGO_COLLECTION_NAME: str = os.getenv("MONGO_COLLECTION_NAME", "state")
