from typing import Dict, List, Set
from telegram import InlineKeyboardMarkup
from config import BOT_USERNAME, FSUB_CHANNELS, OWNER_URL, SUPPORT_URL, UPDATES_URL
from parser import Btn, make_button


def start_keyboard() -> InlineKeyboardMarkup:
    add_url = f"https://t.me/{BOT_USERNAME}?startgroup=true"
    return InlineKeyboardMarkup([
        [
            make_button(Btn("➕ ᴀᴅᴅ ᴍᴇ", url=add_url, style="success")),
            make_button(Btn("📢 ᴜᴘᴅᴀᴛᴇ", url=UPDATES_URL, style="primary")),
        ],
        [
            make_button(Btn("📝 ᴘᴏsᴛ ᴄʀᴇᴀᴛᴇ", callback_data="post_create", style="success")),
            make_button(Btn("➕ ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ", callback_data="add_channel", style="pink")),
        ],
        [
            make_button(Btn("❓ ʜᴇʟᴘ", callback_data="menu_help", style="primary")),
            make_button(Btn("⌨️ ᴄᴏᴍᴍᴀɴᴅs", callback_data="menu_cmds", style="pink")),
        ],
        [
            make_button(Btn("📘 ɢᴜɪᴅᴇ", callback_data="menu_guide", style="success")),
            make_button(Btn("💬 sᴜᴘᴘᴏʀᴛ", url=SUPPORT_URL, style="primary")),
        ],
        [make_button(Btn("👑 ᴏᴡɴᴇʀ", url=OWNER_URL, style="danger"))],
    ])


def fsub_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [make_button(Btn(f"🔔 ᴊᴏɪɴ {ch['title']}", url=ch["url"], style="primary"))]
        for ch in FSUB_CHANNELS
    ]
    rows.append([make_button(Btn("✅ ᴛʀʏ ᴀɢᴀɪɴ", callback_data="check_fsub", style="success"))])
    return InlineKeyboardMarkup(rows)


def commands_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            make_button(Btn("🚀 /sᴛᴀʀᴛ", callback_data="cmd_start", style="primary")),
            make_button(Btn("📝 /ᴘᴏsᴛ", callback_data="cmd_post", style="success")),
        ],
        [
            make_button(Btn("➕ /ᴀᴅᴅᴄʜ", callback_data="cmd_addch", style="pink")),
            make_button(Btn("📣 /ʙʀᴏᴀᴅᴄᴀsᴛ", callback_data="cmd_bcast", style="danger")),
        ],
        [make_button(Btn("🏠 ʙᴀᴄᴋ", callback_data="back_start", style="danger"))],
    ])


def channel_picker_keyboard(channels: Dict[str, str], selected: Set[str]) -> InlineKeyboardMarkup:
    rows = []
    for cid, name in channels.items():
        active = cid in selected
        rows.append([
            make_button(
                Btn(
                    text=f"{'✅ ' if active else '⬜ '}{name} ({cid})",
                    callback_data=f"toggle_ch:{cid}",
                    style="success" if active else "primary",
                )
            )
        ])
    rows.append([
        make_button(Btn("⚙️ ɴᴇxᴛ: sᴇᴛᴛɪɴɢs", callback_data="to_settings", style="pink")),
        make_button(Btn("➕ ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ", callback_data="add_channel", style="success")),
    ])
    rows.append([make_button(Btn("🏠 ᴍᴇɴᴜ", callback_data="back_start", style="danger"))])
    return InlineKeyboardMarkup(rows)


def settings_keyboard(opts: Dict[str, bool]) -> InlineKeyboardMarkup:
    notif = opts.get("notifications", True)
    preview = opts.get("link_preview", False)
    protected = opts.get("protected", False)
    return InlineKeyboardMarkup([
        [
            make_button(Btn("🔔 ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴs", callback_data="noop", style="primary")),
            make_button(Btn("✅ ʏᴇs" if notif else "❌ ɴᴏ", callback_data="toggle_opt:notifications", style="success" if notif else "danger")),
        ],
        [
            make_button(Btn("🔗 ʟɪɴᴋ ᴘʀᴇᴠɪᴇᴡ", callback_data="noop", style="primary")),
            make_button(Btn("✅ ʏᴇs" if preview else "❌ ɴᴏ", callback_data="toggle_opt:link_preview", style="success" if preview else "danger")),
        ],
        [
            make_button(Btn("🔒 ᴘʀᴏᴛᴇᴄᴛᴇᴅ", callback_data="noop", style="primary")),
            make_button(Btn("✅ ʏᴇs" if protected else "❌ ɴᴏ", callback_data="toggle_opt:protected", style="success" if protected else "danger")),
        ],
        [
            make_button(Btn("➡️ ɴᴇxᴛ: ᴍᴇᴅɪᴀ", callback_data="to_media", style="success")),
            make_button(Btn("⬅️ ᴄʜᴀɴɴᴇʟs", callback_data="post_create", style="danger")),
        ],
    ])


def confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            make_button(Btn("✅ sᴇɴᴅ ɴᴏᴡ", callback_data="confirm_send", style="success")),
            make_button(Btn("🔁 ᴄʜᴀɴɴᴇʟs", callback_data="post_create", style="danger")),
        ]
    ])


def dm_welcome_keyboard(group_title: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            make_button(Btn("📢 ᴜᴘᴅᴀᴛᴇ", url=UPDATES_URL, style="primary")),
            make_button(Btn("💬 sᴜᴘᴘᴏʀᴛ", url=SUPPORT_URL, style="pink")),
        ],
        [make_button(Btn(f"✨ {group_title[:24]}", url=f"https://t.me/{BOT_USERNAME}", style="success"))],
    ])
