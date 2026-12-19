from typing import Dict, List
from telegram import InlineKeyboardMarkup
from config import BOT_USERNAME, FSUB_CHANNELS, OWNER_URL, SUPPORT_URL, UPDATES_URL
from parser import Btn, make_button


def channel_help_menu(admin_channels: Dict[str, str]) -> InlineKeyboardMarkup:
    add_url = f"https://t.me/{BOT_USERNAME}?startchannel=true"
    rows = [
        [make_button(Btn("➕ ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ", url=add_url, style="primary"))],
        [
            make_button(Btn("✉️ ᴄʀᴇᴀᴛᴇ ᴘᴏsᴛs", callback_data="create_post", style="success")),
            make_button(Btn("🗂️ ᴍʏ ᴘᴏsᴛs", callback_data="my_posts", style="primary")),
        ],
        [
            make_button(Btn("📚 ᴍᴜʟᴛɪᴘᴏsᴛ", callback_data="create_post", style="primary")),
            make_button(Btn("🧾 ᴀᴜᴛᴏ-ᴄᴏᴍᴘʟᴇᴛᴇ", callback_data="menu_guide", style="primary")),
        ],
        [
            make_button(Btn("👋 ᴡᴇʟᴄᴏᴍᴇ", callback_data="menu_guide", style="primary")),
            make_button(Btn("🏃 ɢᴏᴏᴅʙʏᴇ", callback_data="menu_guide", style="primary")),
        ],
        [
            make_button(Btn("📣 ʙʀᴏᴀᴅᴄᴀsᴛ", callback_data="start_broadcast", style="danger")),
            make_button(Btn("⚙️ sᴇᴛᴛɪɴɢs", callback_data="menu_cmds", style="primary")),
        ],
        [
            make_button(Btn("📢 ᴜᴘᴅᴀᴛᴇ", url=UPDATES_URL, style="primary")),
            make_button(Btn("💬 sᴜᴘᴘᴏʀᴛ", url=SUPPORT_URL, style="primary")),
        ],
        [make_button(Btn("👑 ᴏᴡɴᴇʀ", url=OWNER_URL, style="danger"))],
    ]
    if admin_channels:
        ch_line = ", ".join(f"{v} ({k})" for k, v in list(admin_channels.items())[:3])
        rows.insert(1, [make_button(Btn(f"✅ ᴀᴅᴍɪɴ: {ch_line[:36]}", callback_data="create_post", style="success"))])
    return InlineKeyboardMarkup(rows)


def fsub_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [make_button(Btn(f"🔔 ᴊᴏɪɴ {ch['title']}", url=ch["url"], style="primary"))]
        for ch in FSUB_CHANNELS
    ]
    rows.append([make_button(Btn("✅ ᴛʀʏ ᴀɢᴀɪɴ", callback_data="check_fsub", style="success"))])
    return InlineKeyboardMarkup(rows)


def yes_no_keyboard(prefix: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            make_button(Btn("✅ ʏᴇs", callback_data=f"{prefix}:yes", style="success")),
            make_button(Btn("❌ ɴᴏ", callback_data=f"{prefix}:no", style="danger")),
        ]
    ])


def post_action_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            make_button(Btn("💾 sᴀᴠᴇ ᴘᴏsᴛ", callback_data="save_post", style="primary")),
            make_button(Btn("🚀 sᴇɴᴅ ᴘᴏsᴛ", callback_data="send_post", style="success")),
        ],
        [make_button(Btn("✏️ ᴇᴅɪᴛ ᴅʀᴀꜰᴛ", callback_data="edit_draft", style="danger"))],
    ])


def saved_posts_keyboard(posts: List[dict]) -> InlineKeyboardMarkup:
    rows = []
    for i, p in enumerate(posts[:10]):
        title = (p.get("caption") or "Media Post")[:28]
        rows.append([make_button(Btn(f"📄 {title}", callback_data=f"load_post:{i}", style="primary"))])
    rows.append([make_button(Btn("🏠 ᴍᴇɴᴜ", callback_data="back_menu", style="danger"))])
    return InlineKeyboardMarkup(rows)
