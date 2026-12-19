from typing import Dict, List, Optional
from telegram import InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from config import BOT_USERNAME, OWNER_URL, SUPPORT_URL, UPDATES_URL
from parser import Btn, make_button, random_style


def back_row(target: str = "back_menu") -> List[Btn]:
    return [Btn("⬅️ ʙᴀᴄᴋ", callback_data=target, style=random_style())]


def build_dynamic_keyboard(
    button_defs: List[List[dict]],
    include_back: Optional[str] = None,
) -> InlineKeyboardMarkup:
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


def reply_quick_keyboard(extra_rows: Optional[List[List[str]]] = None) -> ReplyKeyboardMarkup:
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
        defs.insert(
            1,
            [{"text": f"✅ ᴀᴅᴍɪɴ: {names[:36]}", "callback_data": "create_post"}],
        )
    return build_dynamic_keyboard(defs)


def fsub_keyboard(missing_channels: List[Dict[str, str]]) -> InlineKeyboardMarkup:
    defs = [
        [{"text": f"🔔 ᴊᴏɪɴ {ch['title']}", "url": ch["url"]}]
        for ch in missing_channels
    ]
    defs.append([{"text": "✅ ᴛʀʏ ᴀɢᴀɪɴ", "callback_data": "check_fsub"}])
    return build_dynamic_keyboard(defs)


def yes_no_keyboard(prefix: str, back_target: str = "back_menu") -> InlineKeyboardMarkup:
    defs = [
        [
            {"text": "✅ ʏᴇs", "callback_data": f"{prefix}:yes"},
            {"text": "❌ ɴᴏ", "callback_data": f"{prefix}:no"},
        ]
    ]
    return build_dynamic_keyboard(defs, include_back=back_target)


def button_step_keyboard() -> InlineKeyboardMarkup:
    defs = [
        [
            {"text": "⏭️ sᴋɪᴘ ʙᴜᴛᴛᴏɴs", "callback_data": "skip_buttons"},
            {"text": "📘 ʙᴜᴛᴛᴏɴ ɢᴜɪᴅᴇ", "callback_data": "show_btn_guide"},
        ]
    ]
    return build_dynamic_keyboard(defs, include_back="back_content")


def reaction_step_keyboard() -> InlineKeyboardMarkup:
    defs = [
        [
            {"text": "✅ ᴜsᴇ ᴀᴜᴛᴏ ʀᴇᴀᴄᴛ", "callback_data": "opt_react:yes"},
            {"text": "❌ ɴᴏ ʀᴇᴀᴄᴛ", "callback_data": "opt_react:no"},
        ],
        [
            {"text": "🎭 ᴄᴜsᴛᴏᴍ ʀᴇᴀᴄᴛ", "callback_data": "set_auto_reactions"},
            {"text": "📘 ʀᴇᴀᴄᴛ ɢᴜɪᴅᴇ", "callback_data": "show_react_guide"},
        ],
    ]
    return build_dynamic_keyboard(defs, include_back="back_buttons")


def post_action_keyboard() -> InlineKeyboardMarkup:
    defs = [
        [
            {"text": "💾 sᴀᴠᴇ ᴘᴏsᴛ", "callback_data": "save_post"},
            {"text": "🚀 sᴇɴᴅ ᴘᴏsᴛ", "callback_data": "pick_send_target"},
        ],
        [
            {"text": "✏️ ᴇᴅɪᴛ ᴅʀᴀꜰᴛ", "callback_data": "edit_draft"},
            {"text": "⬅️ ʙᴀᴄᴋ", "callback_data": "back_pin"},
        ],
    ]
    return build_dynamic_keyboard(defs)


def send_target_keyboard(admin_channels: Dict[str, str]) -> InlineKeyboardMarkup:
    defs = [
        [{"text": f"📤 {title}", "callback_data": f"send_to:{cid}"}]
        for cid, title in admin_channels.items()
    ]
    if len(admin_channels) > 1:
        defs.append([{"text": "🚀 sᴇɴᴅ ᴀʟʟ ᴀᴅᴍɪɴ ᴄʜᴀɴɴᴇʟs", "callback_data": "send_to:ALL"}])
    return build_dynamic_keyboard(defs, include_back="back_post_actions")


def edit_type_keyboard() -> InlineKeyboardMarkup:
    defs = [
        [{"text": "🔘 ʙᴜᴛᴛᴏɴs ᴄʜᴀɴɢᴇ", "callback_data": "edit_mode:buttons"}],
        [{"text": "🖼️ ɪᴍɢ + ᴄᴀᴘᴛɪᴏɴ", "callback_data": "edit_mode:media"}],
        [{"text": "📝 ᴄᴀᴘᴛɪᴏɴ ᴏɴʟʏ", "callback_data": "edit_mode:caption"}],
    ]
    return build_dynamic_keyboard(defs, include_back="back_menu")


def saved_posts_keyboard(posts: List[dict]) -> InlineKeyboardMarkup:
    defs = [
        [{"text": f"📄 {(p.get('caption') or 'Media Post')[:28]}", "callback_data": f"load_post:{i}"}]
        for i, p in enumerate(posts[:10])
    ]
    return build_dynamic_keyboard(defs, include_back="back_menu")


def stats_keyboard() -> InlineKeyboardMarkup:
    defs = [[{"text": "🔄 ʀᴇꜰʀᴇsʜ", "callback_data": "show_stats"}]]
    return build_dynamic_keyboard(defs, include_back="back_menu")


def input_back_keyboard(back_target: str = "back_menu") -> InlineKeyboardMarkup:
    return build_dynamic_keyboard([], include_back=back_target)
