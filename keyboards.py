from typing import Dict, List, Optional
from telegram import InlineKeyboardMarkup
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


def channel_help_menu(admin_channels: Optional[Dict[str, str]] = None) -> InlineKeyboardMarkup:
    add_url = f"https://t.me/{BOT_USERNAME}?startchannel=true"
    defs = [
        [{"text": "➕ ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ", "url": add_url}],
        [
            {"text": "✉️ ᴄʀᴇᴀᴛᴇ ᴘᴏsᴛs", "callback_data": "create_post"},
            {"text": "👑 ᴏᴡɴᴇʀ", "url": OWNER_URL},
        ],
        [{"text": "📘 ʜᴇʟᴘ ᴍᴇɴᴜ & ᴄᴏᴍᴍᴀɴᴅs", "callback_data": "menu_cmds"}],
        [
            {"text": "📢 ᴜᴘᴅᴀᴛᴇ", "url": UPDATES_URL},
            {"text": "💬 sᴜᴘᴘᴏʀᴛ", "url": SUPPORT_URL},
        ],
    ]
    return build_dynamic_keyboard(defs)


def help_commands_menu() -> InlineKeyboardMarkup:
    defs = [
        [{"text": "✉️ ᴄʀᴇᴀᴛᴇ ᴘᴏsᴛs", "callback_data": "guide_cmd:create_post"}],
        [{"text": "✏️ ᴇᴅɪᴛ ᴀʟʟ ᴘᴏsᴛ", "callback_data": "guide_cmd:edit_post"}],
        [{"text": "🎭 ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ", "callback_data": "guide_cmd:setreact"}],
        [{"text": "🗂️ ᴍʏ ᴘᴏsᴛs", "callback_data": "guide_cmd:my_posts"}],
        [{"text": "📊 sᴛᴀᴛs", "callback_data": "guide_cmd:stats"}],
        [{"text": "📣 ʙʀᴏᴀᴅᴄᴀsᴛ", "callback_data": "guide_cmd:broadcast"}],
        [{"text": "📘 ꜰᴜʟʟ ɢᴜɪᴅᴇ", "callback_data": "guide_cmd:full_guide"}],
    ]
    return build_dynamic_keyboard(defs, include_back="back_menu")


def command_guide_keyboard(action_callback: str) -> InlineKeyboardMarkup:
    defs = [
        [{"text": "▶️ ᴏᴘᴇɴ ꜰᴇᴀᴛᴜʀᴇ", "callback_data": action_callback}],
    ]
    return build_dynamic_keyboard(defs, include_back="menu_cmds")


def confirm_edit_keyboard() -> InlineKeyboardMarkup:
    defs = [
        [
            {"text": "✅ ᴄᴏɴꜰɪʀᴍ ᴇᴅɪᴛ", "callback_data": "confirm_edit_post"},
            {"text": "❌ ᴄᴀɴᴄᴇʟ", "callback_data": "cancel_edit_post"},
        ]
    ]
    return build_dynamic_keyboard(defs, include_back="back_menu")


def send_target_keyboard(admin_channels: Dict[str, str]) -> InlineKeyboardMarkup:
    defs = [
        [{"text": f"▪ {title}", "callback_data": f"ask_send:{cid}"}]
        for cid, title in admin_channels.items()
    ]
    defs.append([
        {"text": "🏠 ᴍᴇɴᴜ", "callback_data": "back_menu"},
        {"text": "⬅️ ʙᴀᴄᴋ", "callback_data": "back_post_actions"},
    ])
    return build_dynamic_keyboard(defs)


def confirm_channel_keyboard(cid: str) -> InlineKeyboardMarkup:
    defs = [
        [{"text": "📩 ᴄᴏɴꜰɪʀᴍ sᴇɴᴅɪɴɢ", "callback_data": f"confirm_send:{cid}"}],
        [{"text": "👍👎 ᴀᴅᴅ ʀᴇᴀᴄᴛɪᴏɴs", "callback_data": f"open_react_builder:{cid}"}],
        [
            {"text": "📤 ꜰᴏʀᴡᴀʀᴅ ᴛᴏ ᴄʜᴀɴɴᴇʟs", "callback_data": "pick_send_target"},
            {"text": "❌ ɴᴏ", "callback_data": "pick_send_target"},
        ],
        [
            {"text": "🏠 ᴍᴇɴᴜ", "callback_data": "back_menu"},
            {"text": "⬅️ ʙᴀᴄᴋ", "callback_data": "pick_send_target"},
        ],
    ]
    return build_dynamic_keyboard(defs)


def reaction_builder_keyboard(cid: str, reactions: List[str]) -> InlineKeyboardMarkup:
    defs = []
    if reactions:
        defs.append([{"text": " ".join(reactions[:6]), "callback_data": f"apply_saved_react:{cid}"}])
    defs.append([{"text": "✅ ᴅᴏɴᴇ & ᴄᴏɴꜰɪʀᴍ", "callback_data": f"ask_send:{cid}"}])
    return build_dynamic_keyboard(defs, include_back=f"ask_send:{cid}")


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
