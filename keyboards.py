from typing import Dict, List
from telegram import InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from config import BOT_USERNAME, FSUB_CHANNELS, OWNER_URL, SUPPORT_URL, UPDATES_URL
from parser import Btn, make_button, random_style


def back_row(target: str = "back_menu") -> List[Btn]:
    return [Btn("⬅️ ʙᴀᴄᴋ", callback_data=target, style=random_style())]


def build_dynamic_keyboard(
    button_defs: List[List[dict]],
    include_back: Optional[str] = None,
) -> InlineKeyboardMarkup:
    """
    Kisi bhi menu ya keyboard me unlimited rows & unlimited buttons add karne ke liye.
    Item format: {"text": "...", "url": "..." | "callback_data": "...", "style": "danger|primary|success"}
    """
    rows = []
    for row in button_defs:
        kb_row = []
        for item in row:
            kb_row.append(
                make_button(
                    Btn(
                        text=item["text"],
                        url=item.get("url"),
                        callback_data=item.get("callback_data"),
                        style=item.get("style") or random_style(),
                    )
                )
            )
        if kb_row:
            rows.append(kb_row)
    if include_back:
        rows.append([make_button(b) for b in back_row(include_back)])
    return InlineKeyboardMarkup(rows)


def reply_quick_keyboard(extra_rows: List[List[str]] | None = None) -> ReplyKeyboardMarkup:
    """
    Reply keyboard me bhi kitne bhi buttons add karne ke liye.
    """
    base = [
        ["📝 ᴘᴏsᴛ ᴄʀᴇᴀᴛᴇ", "✏️ ᴇᴅɪᴛ ᴀʟʟ ᴘᴏsᴛ"],
        ["🎭 ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ", "📘 ꜰᴜʟʟ ɢᴜɪᴅᴇ"],
        ["📊 sᴛᴀᴛs", "📣 ʙʀᴏᴀᴅᴄᴀsᴛ"],
    ]
    if extra_rows:
        base.extend(extra_rows)
    return ReplyKeyboardMarkup(
        [[KeyboardButton(t) for t in r] for r in base],
        resize_keyboard=True,
    )


def channel_help_menu(admin_channels: Dict[str, str]) -> InlineKeyboardMarkup:
    add_url = f"https://t.me/{BOT_USERNAME}?startchannel=true"
    defs = [
        [{"text": "➕ ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ", "url": add_url}],
        [
            {"text": "✉️ ᴄʀᴇᴀᴛᴇ ᴘᴏsᴛs", "callback_data": "create_post"},
            {"text": "✏️ ᴇᴅɪᴛ ᴀʟʟ ᴘᴏsᴛ", "callback_data": "edit_post_link"},
        ],
        [
            {"text": "🎭 ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ", "callback_data": "set_auto_reactions"},
            {"text": "📘 ꜰᴜʟʟ ɢᴜɪᴅᴇ", "callback_data": "full_guide"},
        ],
        [
            {"text": "🗂️ ᴍʏ ᴘᴏsᴛs", "callback_data": "my_posts"},
            {"text": "📊 sᴛᴀᴛs", "callback_data": "show_stats"},
        ],
        [
            {"text": "📣 ʙʀᴏᴀᴅᴄᴀsᴛ", "callback_data": "start_broadcast"},
            {"text": "📢 ᴜᴘᴅᴀᴛᴇ", "url": UPDATES_URL},
        ],
        [
            {"text": "💬 sᴜᴘᴘᴏʀᴛ", "url": SUPPORT_URL},
            {"text": "👑 ᴏᴡɴᴇʀ", "url": OWNER_URL},
        ],
    ]
    if admin_channels:
        names = ", ".join(list(admin_channels.values())[:3])
        defs.insert(1, [{"text": f"✅ ᴀᴅᴍɪɴ: {names[:36]}", "callback_data": "create_post"}])
    return build_dynamic_keyboard(defs)
