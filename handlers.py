from datetime import datetime, timezone
import json
import os
from typing import Any, Dict, List, Optional, Tuple
from telegram import (
    Bot,
    ChatMemberUpdated,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    ReactionTypeEmoji,
    Update,
)
from telegram.error import TelegramError
from telegram.ext import ContextTypes
from config import (
    BOT_USERNAME,
    DEFAULT_REACTIONS,
    FSUB_CHANNELS,
    LOG_GROUP_ID,
    MONGO_COLLECTION_NAME,
    MONGO_DB_NAME,
    MONGO_URI,
    OWNER_ID,
    SEED_ADMIN_CHANNELS,
    START_IMAGE,
    STATE_FILE,
)
from keyboards import (
    button_step_keyboard,
    channel_help_menu,
    command_guide_keyboard,
    confirm_channel_keyboard,
    confirm_edit_keyboard,
    edit_type_keyboard,
    fsub_keyboard,
    help_commands_menu,
    input_back_keyboard,
    post_action_keyboard,
    reaction_builder_keyboard,
    reaction_step_keyboard,
    saved_posts_keyboard,
    send_target_keyboard,
    stats_keyboard,
    yes_no_keyboard,
)
from parser import (
    Btn,
    extract_emojis,
    make_button,
    parse_buttons,
    parse_post_link,
    parse_reaction_rows,
    random_style,
    rows_to_markup,
)

FULL_GUIDE_TEXT = (
    "<blockquote>"
    "📘 <b>ꜰᴜʟʟ ɢᴜɪᴅᴇ — ɴᴏᴠᴀ ꜰᴡᴅ ʙᴏᴛ</b>\n\n"
    "1️⃣ <b>ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ</b>: ʙᴏᴛ ᴋᴏ ᴄʜᴀɴɴᴇʟ ᴍᴇ ᴀᴅᴍɪɴ ʙᴀɴᴀᴏ -> ᴀᴜᴛᴏ-ᴅᴇᴛᴇᴄᴛ ʜᴏɢᴀ (ɢʀᴏᴜᴘs ᴇxᴄʟᴜᴅᴇᴅ).\n"
    "2️⃣ <b>ᴄʀᴇᴀᴛᴇ ᴘᴏsᴛs</b>: ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴ -> ᴍᴇᴅɪᴀ/sᴛɪᴄᴋᴇʀ/ᴄᴀᴘᴛɪᴏɴ -> ʙᴜᴛᴛᴏɴs -> ʀᴇᴀᴄᴛɪᴏɴ -> ᴘɪɴ -> sᴀᴠᴇ/sᴇɴᴅ.\n"
    "3️⃣ <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ (/setreact)</b>: <code>💗 / 💗</code> ʏᴀ <code>🥵 / 😅 / 💗</code>\n"
    "4️⃣ <b>ʙᴜᴛᴛᴏɴs</b>: <code>Label - t.me/LinkExample &amp;&amp; Btn2 - popup: Alert</code>\n"
    "5️⃣ <b>ᴇᴅɪᴛ ᴀʟʟ ᴘᴏsᴛ</b>: ᴘᴏsᴛ ʟɪɴᴋ ʙʜᴇᴊᴏ -> ʙᴜᴛᴛᴏɴs / ɪᴍɢ+ᴄᴀᴘᴛɪᴏɴ / ᴄᴀᴘᴛɪᴏɴ.\n"
    "6️⃣ <b>sᴛᴀᴛs (/stat)</b>: ᴜsᴇʀs, ᴀᴅᴍɪɴ ᴄʜᴀɴɴᴇʟs, sᴀᴠᴇᴅ ᴘᴏsᴛs &amp; sᴇɴᴛ ᴄᴏᴜɴᴛ.\n"
    "</blockquote>"
)

BUTTON_STEP_GUIDE = (
    "<blockquote>"
    "sᴇᴛ ᴛʜᴇ ʙᴜᴛᴛᴏɴs ᴛᴏ ɪɴsᴇʀᴛ ɪɴ ᴛʜᴇ ᴋᴇʏʙᴏᴀʀᴅ ᴜɴᴅᴇʀ ᴛʜᴇ ᴘᴏsᴛ\n"
    "sᴇɴᴅ ᴀ ᴍᴇssᴀɢᴇ sᴛʀᴜᴄᴛᴜʀᴇᴅ ᴀs ꜰᴏʟʟᴏᴡs:\n\n"
    "• ɪɴsᴇʀᴛ ᴀ sɪɴɢʟᴇ ʙᴜᴛᴛᴏɴ:\n"
    "ʙᴜᴛᴛᴏɴ ᴛᴇxᴛ - t.me/LinkExample\n\n"
    "• ɪɴsᴇʀᴛ ᴍᴜʟᴛɪᴘʟᴇ ʙᴜᴛᴛᴏɴs ɪɴ ᴀ sɪɴɢʟᴇ ʟɪɴᴇ:\n"
    "ʙᴜᴛᴛᴏɴ ᴛᴇxᴛ - t.me/LinkExample &amp;&amp; ʙᴜᴛᴛᴏɴ ᴛᴇxᴛ - t.me/LinkExample\n\n"
    "• ɪɴsᴇʀᴛ ᴍᴜʟᴛɪᴘʟᴇ ʀᴏᴡs ᴏꜰ ʙᴜᴛᴛᴏɴs:\n"
    "ʙᴜᴛᴛᴏɴ ᴛᴇxᴛ - t.me/LinkExample\n"
    "ʙᴜᴛᴛᴏɴ ᴛᴇxᴛ - t.me/LinkExample\n\n"
    "• ɪɴsᴇʀᴛ ᴀ ʙᴜᴛᴛᴏɴ ᴛʜᴀᴛ ᴅɪsᴘʟᴀʏs ᴀ ᴘᴏᴘᴜᴘ:\n"
    "ʙᴜᴛᴛᴏɴ ᴛᴇxᴛ - popup: Text of the popup\n"
    "</blockquote>"
)

REACTION_STEP_GUIDE = (
    "<blockquote>"
    "✨ <b>ʀᴇᴀᴄᴛɪᴏɴs ɢᴜɪᴅᴇ (ᴜɴʟɪᴍɪᴛᴇᴅ)</b>\n"
    "• ᴀᴜᴛᴏ ʀᴇᴀᴄᴛ ᴍᴇ ᴄᴜʀʀᴇɴᴛ ᴄʜᴏɪᴄᴇ: <b>{current}</b>\n"
    "• ᴋʜᴜᴅᴋɪ ᴄʜᴏɪᴄᴇ: <code>🎭 ᴄᴜsᴛᴏᴍ ʀᴇᴀᴄᴛ</code> ʏᴀ <code>/setreact</code>\n"
    "• ꜰᴏʀᴍᴀᴛ: <code>💗 / 💗</code> ʏᴀ <code>🥵 / 😅 / 💗</code>\n"
    "</blockquote>"
)

REACTION_BUILDER_GUIDE = (
    "<blockquote>"
    "sᴇɴᴅ ᴛʜᴇ ᴇᴍᴏᴊɪ/ᴛᴇxᴛ ᴛᴏ ɪɴsᴇʀᴛ ᴀs ʀᴇᴀᴄᴛɪᴏɴs ᴛᴏ ᴛʜᴇ ᴘᴏsᴛ ᴏʀ sᴇʟᴇᴄᴛ ᴏɴᴇ ᴏꜰ ᴛʜᴇ sᴜɢɢᴇsᴛɪᴏɴs.\n"
    "sᴇᴘᴀʀᴀᴛᴇ ᴇᴀᴄʜ ᴇᴍᴏᴊɪ/ᴛᴇxᴛ ᴡɪᴛʜ ᴀ sᴘᴀᴄᴇ ᴏʀ <code>/</code>. ᴜᴘ ᴛᴏ 10 ʀᴇᴀᴄᴛɪᴏɴs.\n"
    "ᴇxᴀᴍᴘʟᴇ: <code>💗 / 💗</code> ʏᴀ <code>🥵 / 😅 / 💗</code>"
    "</blockquote>"
)

COMMAND_GUIDES: Dict[str, Tuple[str, str]] = {
    "create_post": (
        "<blockquote>"
        "✉️ <b>ᴄʀᴇᴀᴛᴇ ᴘᴏsᴛs — ɢᴜɪᴅᴇ</b>\n"
        "• ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴ ᴄʜᴜɴᴏ -> ᴍᴇᴅɪᴀ/sᴛɪᴄᴋᴇʀ/ᴄᴀᴘᴛɪᴏɴ ʙʜᴇᴊᴏ\n"
        "• ᴜɴʟɪᴍɪᴛᴇᴅ ʙᴜᴛᴛᴏɴs/ᴘᴏᴘᴜᴘs -> ʀᴇᴀᴄᴛɪᴏɴ -> ᴘɪɴ -> ᴄʜᴀɴɴᴇʟ ᴄᴏɴꜰɪʀᴍ"
        "</blockquote>",
        "create_post",
    ),
    "edit_post": (
        "<blockquote>"
        "✏️ <b>ᴇᴅɪᴛ ᴀʟʟ ᴘᴏsᴛ — ɢᴜɪᴅᴇ</b>\n"
        "• ᴘᴏsᴛ ʟɪɴᴋ (<code>t.me/c/...</code> ʏᴀ <code>t.me/...</code>) ʙʜᴇᴊᴏ\n"
        "• ʙᴜᴛᴛᴏɴs, ɪᴍɢ+ᴄᴀᴘᴛɪᴏɴ, ʏᴀ ᴄᴀᴘᴛɪᴏɴ ᴏɴʟʏ ᴇᴅɪᴛ ᴋᴀʀᴏ"
        "</blockquote>",
        "edit_post_link",
    ),
    "setreact": (
        "<blockquote>"
        "🎭 <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ — ɢᴜɪᴅᴇ</b>\n"
        "• <code>/setreact</code> ʏᴀ ʙᴜᴛᴛᴏɴ sᴇ ᴀᴘɴᴇ ᴇᴍᴏᴊɪs sᴇᴛ ᴋᴀʀᴏ\n"
        "• ꜰᴏʀᴍᴀᴛ: <code>💗 / 💗</code> ʏᴀ <code>🥵 / 😅 / 💗</code>"
        "</blockquote>",
        "set_auto_reactions",
    ),
    "my_posts": (
        "<blockquote>"
        "🗂️ <b>ᴍʏ ᴘᴏsᴛs — ɢᴜɪᴅᴇ</b>\n"
        "• sᴀᴠᴇᴅ ᴅʀᴀꜰᴛs ᴋɪ ʟɪsᴛ ᴅᴇᴋʜᴏ\n"
        "• ᴋɪsɪ ʙʜɪ ᴘᴏsᴛ ᴋᴏ ʟᴏᴀᴅ ᴋᴀʀᴋᴇ ᴄʜᴀɴɴᴇʟ ᴍᴇ ʙʜᴇᴊᴏ"
        "</blockquote>",
        "my_posts",
    ),
    "stats": (
        "<blockquote>"
        "📊 <b>sᴛᴀᴛs — ɢᴜɪᴅᴇ</b>\n"
        "• <code>/stat</code> sᴇ ᴜsᴇʀs, ᴀᴅᴍɪɴ ᴄʜᴀɴɴᴇʟs, sᴀᴠᴇᴅ ᴘᴏsᴛs &amp; sᴇɴᴛ ᴄᴏᴜɴᴛ ᴅᴇᴋʜᴏ"
        "</blockquote>",
        "show_stats",
    ),
    "broadcast": (
        "<blockquote>"
        "📣 <b>ʙʀᴏᴀᴅᴄᴀsᴛ — ɢᴜɪᴅᴇ</b>\n"
        "• ᴘʀɪᴠᴀᴛᴇ ʙᴏᴛ ᴜsᴇʀs ᴋᴏ ᴍᴇssᴀɢᴇ/ᴍᴇᴅɪᴀ ʙʀᴏᴀᴅᴄᴀsᴛ ᴋᴀʀᴏ"
        "</blockquote>",
        "start_broadcast",
    ),
    "full_guide": (FULL_GUIDE_TEXT, "create_post"),
}

_MONGO_COLLECTION = None


def _get_mongo_collection():
    global _MONGO_COLLECTION
    if not MONGO_URI:
        return None
    if _MONGO_COLLECTION is not None:
        return _MONGO_COLLECTION
    try:
        from pymongo import MongoClient

        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=4000)
        _MONGO_COLLECTION = client[MONGO_DB_NAME][MONGO_COLLECTION_NAME]
        return _MONGO_COLLECTION
    except Exception:
        return None


def _filter_channels_only(channels: Dict[str, str]) -> Dict[str, str]:
    filtered: Dict[str, str] = {}
    for cid_str, title in (channels or {}).items():
        if str(cid_str) == str(LOG_GROUP_ID):
            continue
        filtered[str(cid_str)] = title
    return filtered


def load_state() -> Dict[str, Any]:
    default = {
        "users": [],
        "admin_channels": _filter_channels_only(dict(SEED_ADMIN_CHANNELS)),
        "saved_posts": [],
        "sent_count": 0,
        "reactions": list(DEFAULT_REACTIONS),
    }
    col = _get_mongo_collection()
    if col is not None:
        try:
            doc = col.find_one({"_id": "main"})
            if doc:
                doc.pop("_id", None)
                merged = {**default, **doc}
                merged["admin_channels"] = _filter_channels_only(
                    {**SEED_ADMIN_CHANNELS, **merged.get("admin_channels", {})}
                )
                return merged
        except Exception:
            pass

    if not os.path.exists(STATE_FILE):
        return default
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            merged = {**default, **data}
            merged["admin_channels"] = _filter_channels_only(
                {**SEED_ADMIN_CHANNELS, **merged.get("admin_channels", {})}
            )
            return merged
    except Exception:
        return default


def save_state(state: Dict[str, Any]) -> None:
    state = dict(state)
    state["admin_channels"] = _filter_channels_only(state.get("admin_channels", {}))
    col = _get_mongo_collection()
    if col is not None:
        try:
            col.update_one({"_id": "main"}, {"$set": state}, upsert=True)
        except Exception:
            pass
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def record_user(user_id: int) -> None:
    state = load_state()
    if user_id not in state["users"]:
        state["users"].append(user_id)
        save_state(state)


def get_admin_channels() -> Dict[str, str]:
    return _filter_channels_only(load_state().get("admin_channels", {}))


def set_admin_channel(chat_id: int, title: str, is_admin: bool) -> None:
    if int(chat_id) == int(LOG_GROUP_ID):
        return
    state = load_state()
    key = str(chat_id)
    if is_admin:
        state["admin_channels"][key] = title
    else:
        state["admin_channels"].pop(key, None)
    save_state(state)


def increment_sent_count(amount: int = 1) -> None:
    state = load_state()
    state["sent_count"] = int(state.get("sent_count", 0)) + amount
    save_state(state)


async def sync_admin_channels_on_startup(bot: Bot) -> None:
    state = load_state()
    channels: Dict[str, str] = _filter_channels_only(state.get("admin_channels", {}))
    me = await bot.get_me()
    updated: Dict[str, str] = {}

    for cid_str, title in channels.items():
        try:
            cid = int(cid_str)
            chat = await bot.get_chat(cid)
            if chat.type != "channel":
                continue
            member = await bot.get_chat_member(cid, me.id)
            if member.status in ("administrator", "creator"):
                updated[str(cid)] = chat.title or title
        except TelegramError:
            continue

    state["admin_channels"] = updated
    save_state(state)


async def get_user_admin_channels(user_id: int, bot: Bot) -> Dict[str, str]:
    all_channels = get_admin_channels()
    if user_id == OWNER_ID:
        return all_channels

    allowed: Dict[str, str] = {}
    for cid_str, title in all_channels.items():
        try:
            cid = int(cid_str)
            member = await bot.get_chat_member(cid, user_id)
            if member.status in ("administrator", "creator"):
                allowed[cid_str] = title
        except TelegramError:
            continue
    return allowed


async def is_user_allowed(user_id: int, bot: Bot) -> bool:
    if user_id == OWNER_ID:
        return True
    return bool(await get_user_admin_channels(user_id, bot))


async def get_missing_fsub_channels(user_id: int, bot: Bot) -> List[Dict[str, str]]:
    if user_id == OWNER_ID:
        return []
    missing: List[Dict[str, str]] = []
    for ch in FSUB_CHANNELS:
        try:
            member = await bot.get_chat_member(f"@{ch['username']}", user_id)
            if member.status in ("left", "kicked"):
                missing.append(ch)
        except TelegramError:
            continue
    return missing


async def send_log_page(context: ContextTypes.DEFAULT_TYPE, action: str, user: Any, extra: str = "") -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    uname = f"@{user.username}" if getattr(user, "username", None) else "ɴᴏɴᴇ"
    text = (
        "<blockquote>"
        f"📋 <b>ɴᴏᴠᴀ ʟᴏɢ ᴘᴀɢᴇ</b>\n"
        f"• ᴀᴄᴛɪᴏɴ: <b>{action}</b>\n"
        f"• ʙᴏᴛ: @{BOT_USERNAME}\n"
        f"• ᴜsᴇʀ: <b>{getattr(user, 'full_name', 'ᴜsᴇʀ')}</b> ({uname})\n"
        f"• ɪᴅ: <code>{getattr(user, 'id', 0)}</code>\n"
        f"• ᴛɪᴍᴇ: <code>{now}</code>\n"
        f"{extra}"
        "</blockquote>"
    )
    try:
        await context.bot.send_message(chat_id=LOG_GROUP_ID, text=text, parse_mode="HTML")
    except TelegramError:
        pass


def _menu_caption(admin_channels: Dict[str, str]) -> str:
    return (
        "<blockquote>"
        "✨ <b>ɴᴏᴠᴀ ᴄʜᴀɴɴᴇʟ ʜᴇʟᴘ</b>\n"
        f"• ᴀᴅᴍɪɴ ᴄʜᴀɴɴᴇʟs: <b>{len(admin_channels)}</b>\n"
        "• ᴄʀᴇᴀᴛᴇ ᴘᴏsᴛs, ʀᴇᴀᴄᴛɪᴏɴs, ᴘɪɴ &amp; sᴀᴠᴇ\n"
        "• ꜰᴜᴛᴜʀᴇ-ᴇᴅɪᴛᴀʙʟᴇ ᴍᴏᴅᴜʟᴀʀ ʙᴏᴛ"
        "</blockquote>"
    )


def _stats_text() -> str:
    state = load_state()
    return (
        "<blockquote>"
        "📊 <b>ʙᴏᴛ sᴛᴀᴛs</b>\n"
        f"• ᴛᴏᴛᴀʟ ᴜsᴇʀs: <b>{len(state.get('users', []))}</b>\n"
        f"• ᴀᴅᴍɪɴ ᴄʜᴀɴɴᴇʟs: <b>{len(state.get('admin_channels', {}))}</b>\n"
        f"• sᴀᴠᴇᴅ ᴘᴏsᴛs: <b>{len(state.get('saved_posts', []))}</b>\n"
        f"• ᴛᴏᴛᴀʟ sᴇɴᴛ ᴄᴏᴜɴᴛs: <b>{int(state.get('sent_count', 0))}</b>\n"
        f"• ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴs: <b>{' '.join(state.get('reactions', DEFAULT_REACTIONS))}</b>"
        "</blockquote>"
    )


def _build_post_markup(draft: Dict[str, Any], strip_style: bool = False):
    rows = []
    for row in (draft.get("buttons") or []):
        new_row = []
        for item in row:
            d = dict(item)
            if strip_style:
                d.pop("style", None)
            new_row.append(d)
        if new_row:
            rows.append(new_row)

    for r_idx, e_row in enumerate(draft.get("reaction_rows") or []):
        btn_def = {
            "text": " / ".join(e_row),
            "popup": f"Reaction: {' '.join(e_row)}",
            "cb": f"pop:r:{r_idx}",
        }
        if not strip_style:
            btn_def["style"] = random_style()
        rows.append([btn_def])
    return rows_to_markup(rows)


def _format_channel_caption(draft: Dict[str, Any], channel_title: str = "") -> str:
    raw_cap = (draft.get("caption") or "").strip()
    if not raw_cap:
        return ""
    if "<blockquote" in raw_cap:
        return raw_cap
    return f"<blockquote>{raw_cap}</blockquote>"


async def _publish_draft_to_channel(
    context: ContextTypes.DEFAULT_TYPE,
    cid: int,
    draft: Dict[str, Any],
    channel_title: str = "",
    override_reactions: Optional[List[str]] = None,
) -> None:
    active_reactions = (
        override_reactions
        if override_reactions is not None
        else (draft.get("custom_reactions") or load_state().get("reactions", DEFAULT_REACTIONS))
    )
    final_caption = _format_channel_caption(draft, channel_title)
    spoiler = bool(draft.get("spoiler"))

    async def _send_with_markup(markup):
        if draft.get("sticker"):
            return await context.bot.send_sticker(
                chat_id=cid,
                sticker=draft["sticker"],
                reply_markup=markup,
                disable_notification=not draft.get("notify", True),
            )
        if draft.get("video"):
            return await context.bot.send_video(
                chat_id=cid,
                video=draft["video"],
                caption=final_caption or None,
                parse_mode="HTML" if final_caption else None,
                has_spoiler=spoiler,
                reply_markup=markup,
                disable_notification=not draft.get("notify", True),
            )
        if draft.get("animation"):
            return await context.bot.send_animation(
                chat_id=cid,
                animation=draft["animation"],
                caption=final_caption or None,
                parse_mode="HTML" if final_caption else None,
                has_spoiler=spoiler,
                reply_markup=markup,
                disable_notification=not draft.get("notify", True),
            )
        if draft.get("photo"):
            return await context.bot.send_photo(
                chat_id=cid,
                photo=draft["photo"],
                caption=final_caption or None,
                parse_mode="HTML" if final_caption else None,
                has_spoiler=spoiler,
                reply_markup=markup,
                disable_notification=not draft.get("notify", True),
            )
        if not final_caption:
            raise ValueError("Text must be non-empty")
        return await context.bot.send_message(
            chat_id=cid,
            text=final_caption,
            parse_mode="HTML",
            reply_markup=markup,
            disable_notification=not draft.get("notify", True),
        )

    markup = _build_post_markup(draft, strip_style=False)
    try:
        sent = await _send_with_markup(markup)
    except TelegramError:
        plain_markup = _build_post_markup(draft, strip_style=True)
        sent = await _send_with_markup(plain_markup)

    if (draft.get("reactions") or override_reactions) and active_reactions:
        try:
            await context.bot.set_message_reaction(
                chat_id=cid,
                message_id=sent.message_id,
                reaction=[ReactionTypeEmoji(e) for e in active_reactions[:10]],
            )
        except TelegramError:
            pass

    if draft.get("pin"):
        try:
            await context.bot.pin_chat_message(
                chat_id=cid,
                message_id=sent.message_id,
                disable_notification=True,
            )
        except TelegramError:
            pass

    increment_sent_count(1)


async def _prompt_content(message, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["step"] = "wait_content"
    await message.reply_text(
        "<blockquote>🖼️ <b>ᴘʜᴏᴛᴏ / ᴠɪᴅᴇᴏ / ɢɪꜰ / sᴛɪᴄᴋᴇʀ (sᴘᴏɪʟᴇʀ ʙʜɪ sᴜᴘᴘᴏʀᴛᴇᴅ) + ᴄᴀᴘᴛɪᴏɴ ʏᴀ ᴏɴʟʏ ᴄᴀᴘᴛɪᴏɴ ʙʜᴇᴊᴏ:</b></blockquote>",
        parse_mode="HTML",
        reply_markup=input_back_keyboard("back_notify"),
    )


async def _prompt_buttons(message, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["step"] = "wait_buttons"
    await message.reply_text(
        BUTTON_STEP_GUIDE,
        parse_mode="HTML",
        reply_markup=button_step_keyboard(),
    )


async def _prompt_reactions(message, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["step"] = None
    current = " ".join(load_state().get("reactions", DEFAULT_REACTIONS)) or "—"
    await message.reply_text(
        REACTION_STEP_GUIDE.format(current=current),
        parse_mode="HTML",
        reply_markup=reaction_step_keyboard(),
    )


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    msg = update.effective_message
    if not user or not msg:
        return
    record_user(user.id)

    missing = await get_missing_fsub_channels(user.id, context.bot)
    if missing:
        await msg.reply_text(
            "<blockquote>🔒 <b>ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪʙᴇ</b>\nᴊᴏ ᴄʜᴀɴɴᴇʟs ʙᴀǫɪ ʜᴀɪɴ ᴡᴏ ᴊᴏɪɴ ᴋᴀʀᴏ:</blockquote>",
            parse_mode="HTML",
            reply_markup=fsub_keyboard(missing),
        )
        return

    admin_channels = await get_user_admin_channels(user.id, context.bot)
    context.user_data["step"] = None
    if START_IMAGE.startswith("http"):
        await msg.reply_photo(
            photo=START_IMAGE,
            caption=_menu_caption(admin_channels),
            parse_mode="HTML",
            reply_markup=channel_help_menu(admin_channels),
        )
    else:
        await msg.reply_text(
            _menu_caption(admin_channels),
            parse_mode="HTML",
            reply_markup=channel_help_menu(admin_channels),
        )
    await send_log_page(context, "sᴛᴀʀᴛ", user)


async def stat_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not user or user.id != OWNER_ID:
        return
    await update.effective_message.reply_text(_stats_text(), parse_mode="HTML", reply_markup=stats_keyboard())


async def syncch_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    msg = update.effective_message
    if not user or not msg or user.id != OWNER_ID:
        return

    state = load_state()
    channels: Dict[str, str] = _filter_channels_only(dict(state.get("admin_channels", {})))
    for arg in context.args or []:
        arg = arg.strip()
        if arg.lstrip("-").isdigit():
            channels[arg] = arg

    me = await context.bot.get_me()
    synced: Dict[str, str] = {}
    for cid_str, old_title in channels.items():
        try:
            cid = int(cid_str)
            chat = await context.bot.get_chat(cid)
            if chat.type != "channel":
                continue
            member = await context.bot.get_chat_member(cid, me.id)
            if member.status in ("administrator", "creator"):
                synced[str(cid)] = chat.title or old_title
        except TelegramError:
            continue

    state["admin_channels"] = synced
    save_state(state)
    await msg.reply_text(
        f"<blockquote>✅ <b>sʏɴᴄᴇᴅ ᴄʜᴀɴɴᴇʟs: {len(synced)}</b></blockquote>",
        parse_mode="HTML",
        reply_markup=channel_help_menu(synced),
    )


async def guide_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not user:
        return
    record_user(user.id)
    await update.effective_message.reply_text(
        FULL_GUIDE_TEXT,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[make_button(Btn("⬅️ ʙᴀᴄᴋ", callback_data="back_menu", style=random_style()))]]),
    )


async def setreact_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    msg = update.effective_message
    if not user or not msg:
        return
    if not await is_user_allowed(user.id, context.bot):
        await msg.reply_text("Pehle kisi channel me khud aur bot ko Admin banao!")
        return
    current = " ".join(load_state().get("reactions", DEFAULT_REACTIONS))
    context.user_data["step"] = "wait_reactions"
    await msg.reply_text(
        f"<blockquote>🎭 <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ sᴇᴛᴛᴇʀ</b>\n• ᴄᴜʀʀᴇɴᴛ: <b>{current}</b>\n<code>💗 / 💗\n🥵 / 😅 / 💗</code></blockquote>",
        parse_mode="HTML",
        reply_markup=input_back_keyboard("back_menu"),
    )


async def on_my_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cmu: ChatMemberUpdated = update.my_chat_member
    if not cmu or cmu.chat.type != "channel":
        return
    if int(cmu.chat.id) == int(LOG_GROUP_ID):
        return

    is_admin = cmu.new_chat_member.status in ("administrator", "creator")
    channel_title = cmu.chat.title or str(cmu.chat.id)
    set_admin_channel(cmu.chat.id, channel_title, is_admin)

    if not is_admin:
        return

    actor = cmu.from_user
    admin_channels = get_admin_channels()

    if actor and not actor.is_bot:
        context.user_data["draft"] = {
            "reactions": False,
            "pin": False,
            "notify": True,
            "spoiler": False,
            "sticker": None,
            "buttons": [],
            "reaction_rows": [],
            "custom_reactions": [],
            "target_channel_id": str(cmu.chat.id),
        }
        context.user_data["step"] = None
        try:
            await context.bot.send_message(
                chat_id=actor.id,
                text=(
                    f"<blockquote>✅ <b>{channel_title}</b> ᴍᴇ ᴀᴅᴍɪɴ ʙᴀɴ ɢᴀʏᴀ!\n"
                    "🔔 <b>sᴀʙᴋᴏ ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴ ʙʜᴇᴊɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>"
                ),
                parse_mode="HTML",
                reply_markup=yes_no_keyboard("opt_notify", "back_menu"),
            )
        except TelegramError:
            pass

    if not actor or actor.id != OWNER_ID:
        try:
            await context.bot.send_message(
                chat_id=OWNER_ID,
                text=_menu_caption(admin_channels) + f"\n✅ <b>{channel_title}</b> ᴍᴇ ᴀᴅᴍɪɴ ʜᴏ ɢᴀʏᴀ!",
                parse_mode="HTML",
                reply_markup=channel_help_menu(admin_channels),
            )
        except TelegramError:
            pass

    await send_log_page(
        context,
        "ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ (ᴀᴜᴛᴏ)",
        actor or cmu.new_chat_member.user,
        f"• ᴄʜᴀɴɴᴇʟ: <b>{channel_title}</b>",
    )


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    user = q.from_user if q else None
    if not q or not user:
        return
    data = q.data or ""

    if data == "check_fsub":
        missing = await get_missing_fsub_channels(user.id, context.bot)
        if not missing:
            await q.answer("Verified!")
            await start_cmd(update, context)
        else:
            await q.answer("Jo channels baaki hain pehle unhe join karo!", show_alert=True)
            await q.message.reply_text(
                "<blockquote>🔒 <b>ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪʙᴇ</b></blockquote>",
                parse_mode="HTML",
                reply_markup=fsub_keyboard(missing),
            )
        return

    if data.startswith("pop:"):
        parts = data.split(":")
        if parts[1] == "r":
            r_idx = int(parts[2])
            rows = (context.user_data.get("draft") or {}).get("reaction_rows") or []
            label = " / ".join(rows[r_idx]) if r_idx < len(rows) else "Reaction"
            await q.answer(f"Reaction: {label}", show_alert=True)
            return
        draft = context.user_data.get("draft", {})
        r_i, c_i = int(parts[1]), int(parts[2])
        rows = draft.get("buttons", [])
        popup_text = rows[r_i][c_i].get("popup", "Info")
        await q.answer(popup_text, show_alert=True)
        return

    if data in ("show_stats", "start_broadcast") and user.id != OWNER_ID:
        await q.answer("Owner only.", show_alert=True)
        return

    admin_channels = await get_user_admin_channels(user.id, context.bot)
    public_nav = data in ("back_menu", "menu_cmds", "full_guide", "menu_guide") or data.startswith("guide_cmd:")
    if not admin_channels and user.id != OWNER_ID and not public_nav:
        await q.answer("Pehle kisi channel me khud aur bot ko Admin banao!", show_alert=True)
        return

    if data == "menu_cmds":
        await q.answer()
        await q.message.reply_text(
            "<blockquote>📘 <b>ʜᴇʟᴘ ᴍᴇɴᴜ &amp; ᴄᴏᴍᴍᴀɴᴅs</b>\nᴋɪsɪ ʙʜɪ ᴄᴏᴍᴍᴀɴᴅ ᴋᴀ ɢᴜɪᴅᴇ ᴅᴇᴋʜɴᴇ ᴋᴇ ʟɪʏᴇ ʙᴜᴛᴛᴏɴ ᴅᴀʙᴀᴏ:</blockquote>",
            parse_mode="HTML",
            reply_markup=help_commands_menu(),
        )
        return

    if data.startswith("guide_cmd:"):
        key = data.split(":", 1)[1]
        entry = COMMAND_GUIDES.get(key)
        if not entry:
            await q.answer("Guide not found.", show_alert=True)
            return
        guide_text, target_cb = entry
        await q.answer()
        await q.message.reply_text(
            guide_text,
            parse_mode="HTML",
            reply_markup=command_guide_keyboard(target_cb),
        )
        return

    if data == "back_menu":
        context.user_data["step"] = None
        await q.answer()
        await q.message.reply_text(_menu_caption(admin_channels), parse_mode="HTML", reply_markup=channel_help_menu(admin_channels))
        return

    if data == "back_notify":
        context.user_data["step"] = None
        await q.answer()
        await q.message.reply_text(
            "<blockquote>🔔 <b>sᴀʙᴋᴏ ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴ ʙʜᴇᴊɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_notify", "back_menu"),
        )
        return

    if data == "back_content":
        await q.answer()
        await _prompt_content(q.message, context)
        return

    if data == "back_buttons":
        await q.answer()
        await _prompt_buttons(q.message, context)
        return

    if data == "back_react":
        await q.answer()
        await _prompt_reactions(q.message, context)
        return

    if data == "back_pin":
        context.user_data["step"] = None
        await q.answer()
        await q.message.reply_text(
            "<blockquote>📌 <b>ᴄᴏɴꜰɪʀᴍ ᴋᴀʀᴏ: ᴄʜᴀɴɴᴇʟ ᴍᴇ ᴘɪɴ ᴋᴀʀɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_pin", "back_react"),
        )
        return

    if data == "back_post_actions":
        await q.answer()
        await q.message.reply_text(
            "<blockquote>💾 <b>sᴀᴠᴇ ᴘᴏsᴛ ʏᴀ sᴇɴᴅ ᴘᴏsᴛ ᴄʜᴜɴᴏ:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=post_action_keyboard(),
        )
        return

    if data == "show_btn_guide":
        await q.answer()
        await q.message.reply_text(BUTTON_STEP_GUIDE, parse_mode="HTML", reply_markup=button_step_keyboard())
        return

    if data == "skip_buttons":
        context.user_data.setdefault("draft", {})["buttons"] = []
        await q.answer("Skipped")
        await _prompt_reactions(q.message, context)
        return

    if data == "show_react_guide":
        current = " ".join(load_state().get("reactions", DEFAULT_REACTIONS)) or "—"
        await q.answer()
        await q.message.reply_text(
            REACTION_STEP_GUIDE.format(current=current),
            parse_mode="HTML",
            reply_markup=reaction_step_keyboard(),
        )
        return

    if data == "show_stats":
        await q.answer()
        await q.message.reply_text(_stats_text(), parse_mode="HTML", reply_markup=stats_keyboard())
        return

    if data == "full_guide":
        await q.answer()
        await q.message.reply_text(
            FULL_GUIDE_TEXT,
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[make_button(Btn("⬅️ ʙᴀᴄᴋ", callback_data="back_menu", style=random_style()))]]),
        )
        return

    if data == "set_auto_reactions":
        current = " ".join(load_state().get("reactions", DEFAULT_REACTIONS))
        context.user_data["step"] = "wait_reactions"
        await q.answer()
        await q.message.reply_text(
            f"<blockquote>🎭 <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ sᴇᴛᴛᴇʀ</b>\n• ᴄᴜʀʀᴇɴᴛ: <b>{current}</b>\n<code>💗 / 💗\n🥵 / 😅 / 💗</code></blockquote>",
            parse_mode="HTML",
            reply_markup=input_back_keyboard("back_menu"),
        )
        return

    if data == "create_post":
        if not admin_channels:
            await q.answer("Pehle kisi channel me khud aur bot ko Admin banao!", show_alert=True)
            return
        context.user_data["draft"] = {
            "reactions": False,
            "pin": False,
            "notify": True,
            "spoiler": False,
            "sticker": None,
            "buttons": [],
            "reaction_rows": [],
            "custom_reactions": [],
        }
        context.user_data["step"] = None
        await q.answer()
        await q.message.reply_text(
            "<blockquote>🔔 <b>sᴀʙᴋᴏ ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴ ʙʜᴇᴊɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_notify", "back_menu"),
        )
        return

    if data.startswith("opt_notify:"):
        context.user_data.setdefault("draft", {})["notify"] = data.endswith(":yes")
        await q.answer()
        await _prompt_content(q.message, context)
        return

    if data.startswith("opt_react:"):
        context.user_data.setdefault("draft", {})["reactions"] = data.endswith(":yes")
        await q.answer()
        await q.message.reply_text(
            "<blockquote>📌 <b>ᴄᴏɴꜰɪʀᴍ ᴋᴀʀᴏ: ᴄʜᴀɴɴᴇʟ ᴍᴇ ᴘɪɴ ᴋᴀʀɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_pin", "back_react"),
        )
        return

    if data.startswith("opt_pin:"):
        context.user_data.setdefault("draft", {})["pin"] = data.endswith(":yes")
        await q.answer()
        await q.message.reply_text(
            "<blockquote>💾 <b>sᴀᴠᴇ ᴘᴏsᴛ ʏᴀ sᴇɴᴅ ᴘᴏsᴛ ᴄʜᴜɴᴏ:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=post_action_keyboard(),
        )
        return

    if data == "save_post":
        draft = context.user_data.get("draft")
        if not draft:
            await q.answer("Draft empty hai.", show_alert=True)
            return
        state = load_state()
        state["saved_posts"].append(dict(draft))
        save_state(state)
        await q.answer("Saved!")
        await q.message.reply_text(
            "<blockquote>✅ <b>ᴘᴏsᴛ sᴀᴠᴇᴅ!</b></blockquote>",
            parse_mode="HTML",
            reply_markup=channel_help_menu(admin_channels),
        )
        return

    if data == "my_posts":
        posts = load_state().get("saved_posts", [])
        if not posts:
            await q.answer("Koi saved post nahi hai.", show_alert=True)
            return
        await q.answer()
        await q.message.reply_text("<blockquote>🗂️ <b>sᴀᴠᴇᴅ ᴘᴏsᴛs</b></blockquote>", parse_mode="HTML", reply_markup=saved_posts_keyboard(posts))
        return

    if data.startswith("load_post:"):
        idx = int(data.split(":", 1)[1])
        posts = load_state().get("saved_posts", [])
        if 0 <= idx < len(posts):
            context.user_data["draft"] = dict(posts[idx])
            await q.answer("Loaded!")
            await q.message.reply_text("<blockquote>📄 <b>ᴘᴏsᴛ ʟᴏᴀᴅᴇᴅ</b></blockquote>", parse_mode="HTML", reply_markup=post_action_keyboard())
        else:
            await q.answer("Post not found.", show_alert=True)
        return

    if data == "edit_draft":
        await q.answer()
        await _prompt_content(q.message, context)
        return

    if data == "pick_send_target":
        if not context.user_data.get("draft") or not admin_channels:
            await q.answer("Draft ya admin channel missing hai.", show_alert=True)
            return
        await q.answer()
        await q.message.reply_text(
            "<blockquote>sᴇʟᴇᴄᴛ ᴛʜᴇ ᴄʜᴀɴɴᴇʟ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ sᴇɴᴅ ᴛʜᴇ ᴘᴏsᴛ ᴛᴏ</blockquote>",
            parse_mode="HTML",
            reply_markup=send_target_keyboard(admin_channels),
        )
        return

    if data.startswith("ask_send:"):
        cid = data.split(":", 1)[1]
        title = admin_channels.get(cid)
        if not title:
            await q.answer("Channel nahi mila.", show_alert=True)
            return
        context.user_data["step"] = None
        await q.answer()
        await q.message.reply_text(
            f"<blockquote>ʏᴏᴜ ᴀʀᴇ sᴇɴᴅɪɴɢ ᴛʜᴇ ᴘᴏsᴛ ɪɴ ᴛʜɪs ᴄʜᴀɴɴᴇʟ:\n• <b>{title}</b></blockquote>",
            parse_mode="HTML",
            reply_markup=confirm_channel_keyboard(cid),
        )
        return

    if data.startswith("open_react_builder:"):
        cid = data.split(":", 1)[1]
        context.user_data["step"] = "wait_post_reactions"
        context.user_data["react_target_cid"] = cid
        saved_rx = load_state().get("reactions", DEFAULT_REACTIONS)
        await q.answer()
        await q.message.reply_text(
            REACTION_BUILDER_GUIDE,
            parse_mode="HTML",
            reply_markup=reaction_builder_keyboard(cid, saved_rx),
        )
        return

    if data.startswith("apply_saved_react:"):
        cid = data.split(":", 1)[1]
        saved_rx = load_state().get("reactions", DEFAULT_REACTIONS)
        draft = context.user_data.setdefault("draft", {})
        draft["reactions"] = True
        draft["custom_reactions"] = list(saved_rx)
        draft["reaction_rows"] = [saved_rx[:2]] if saved_rx else []
        context.user_data["step"] = None
        title = admin_channels.get(cid, "Channel")
        await q.answer("Reactions added!")
        await q.message.reply_text(
            f"<blockquote>✅ <b>ʀᴇᴀᴄᴛɪᴏɴs ᴀᴅᴅᴇᴅ</b>\n• <b>{title}</b></blockquote>",
            parse_mode="HTML",
            reply_markup=confirm_channel_keyboard(cid),
        )
        return

    if data.startswith("confirm_send:"):
        cid = data.split(":", 1)[1]
        draft = context.user_data.get("draft")
        if not draft or cid not in admin_channels:
            await q.answer("Draft ya channel missing hai.", show_alert=True)
            return
        title = admin_channels.get(cid, "")
        try:
            await _publish_draft_to_channel(context, int(cid), draft, channel_title=title)
        except TelegramError as exc:
            await q.answer("Send failed!", show_alert=True)
            await q.message.reply_text(
                f"<blockquote>❌ <b>sᴇɴᴅ ꜰᴀɪʟᴇᴅ</b>\n• ᴄʜᴀɴɴᴇʟ: <b>{title}</b>\n• ᴇʀʀᴏʀ: <code>{exc}</code></blockquote>",
                parse_mode="HTML",
                reply_markup=confirm_channel_keyboard(cid),
            )
            return
        except Exception as exc:
            await q.answer("Error!", show_alert=True)
            await q.message.reply_text(
                f"<blockquote>❌ <b>ᴇʀʀᴏʀ</b>\n<code>{exc}</code></blockquote>",
                parse_mode="HTML",
                reply_markup=confirm_channel_keyboard(cid),
            )
            return

        context.user_data["draft"] = None
        await q.answer("Sent!")
        await q.message.reply_text(
            "<blockquote>🚀 <b>ᴘᴏsᴛ sᴇɴᴛ!</b></blockquote>",
            parse_mode="HTML",
            reply_markup=channel_help_menu(admin_channels),
        )
        return

    if data == "edit_post_link":
        context.user_data["step"] = "wait_edit_link"
        context.user_data.pop("pending_edit", None)
        await q.answer()
        await q.message.reply_text(
            "<blockquote>✏️ <b>ᴇᴅɪᴛ ᴀʟʟ ᴘᴏsᴛ</b>\nᴊɪs ᴘᴏsᴛ ᴋᴏ ᴇᴅɪᴛ ᴋᴀʀɴᴀ ʜᴀɪ ᴜsᴋᴀ ʟɪɴᴋ ʙʜᴇᴊᴏ:</blockquote>",
            parse_mode="HTML",
            reply_markup=input_back_keyboard("back_menu"),
        )
        return

    if data.startswith("edit_mode:"):
        mode = data.split(":", 1)[1]
        step_map = {"buttons": "wait_edit_buttons", "media": "wait_edit_media", "caption": "wait_edit_caption"}
        context.user_data["step"] = step_map[mode]
        prompts = {
            "buttons": BUTTON_STEP_GUIDE,
            "media": "🖼️ <b>ɴᴀʏɪ ɪᴍɢ + ᴄᴀᴘᴛɪᴏɴ ʙʜᴇᴊᴏ:</b>",
            "caption": "📝 <b>ɴᴀʏᴀ ᴄᴀᴘᴛɪᴏɴ ʙʜᴇᴊᴏ:</b>",
        }
        await q.answer()
        await q.message.reply_text(prompts[mode], parse_mode="HTML", reply_markup=input_back_keyboard("back_menu"))
        return

    if data == "confirm_edit_post":
        pending = context.user_data.get("pending_edit")
        target = context.user_data.get("edit_target")
        if not pending or not target:
            await q.answer("Pending edit nahi mila.", show_alert=True)
            return
        chat_id, msg_id = target
        mode = pending.get("mode")
        try:
            if mode == "buttons":
                await context.bot.edit_message_reply_markup(
                    chat_id=chat_id,
                    message_id=msg_id,
                    reply_markup=pending.get("markup"),
                )
            elif mode == "media":
                media = InputMediaPhoto(
                    media=pending["photo"],
                    caption=pending.get("caption") or "",
                    parse_mode="HTML",
                )
                await context.bot.edit_message_media(
                    chat_id=chat_id,
                    message_id=msg_id,
                    media=media,
                )
            elif mode == "caption":
                cap = pending.get("caption") or ""
                try:
                    await context.bot.edit_message_caption(
                        chat_id=chat_id,
                        message_id=msg_id,
                        caption=cap,
                        parse_mode="HTML",
                    )
                except TelegramError:
                    await context.bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=msg_id,
                        text=cap,
                        parse_mode="HTML",
                    )
        except TelegramError as exc:
            await q.answer("Edit failed!", show_alert=True)
            await q.message.reply_text(
                f"<blockquote>❌ <b>ᴇᴅɪᴛ ꜰᴀɪʟᴇᴅ</b>\n<code>{exc}</code></blockquote>",
                parse_mode="HTML",
                reply_markup=edit_type_keyboard(),
            )
            return

        context.user_data.pop("pending_edit", None)
        context.user_data["step"] = None
        await q.answer("Edited!")
        await q.message.reply_text(
            "<blockquote>✅ <b>ᴘᴏsᴛ ᴇᴅɪᴛ ʜᴏ ɢᴀʏᴀ!</b></blockquote>",
            parse_mode="HTML",
            reply_markup=channel_help_menu(admin_channels),
        )
        return

    if data == "cancel_edit_post":
        context.user_data.pop("pending_edit", None)
        context.user_data["step"] = None
        await q.answer("Cancelled")
        await q.message.reply_text(
            "<blockquote>❌ <b>ᴇᴅɪᴛ ᴄᴀɴᴄᴇʟ ʜᴏ ɢᴀʏᴀ.</b></blockquote>",
            parse_mode="HTML",
            reply_markup=edit_type_keyboard(),
        )
        return

    if data == "start_broadcast":
        context.user_data["step"] = "wait_broadcast"
        await q.answer()
        await q.message.reply_text(
            "<blockquote>📣 <b>ᴘʀɪᴠᴀᴛᴇ ʙʀᴏᴀᴅᴄᴀsᴛ ᴍᴇssᴀɢᴇ ʙʜᴇᴊᴏ:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=input_back_keyboard("back_menu"),
        )
        return

    if data in ("menu_guide",):
        await q.answer()
        await q.message.reply_text(
            FULL_GUIDE_TEXT,
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[make_button(Btn("⬅️ ʙᴀᴄᴋ", callback_data="back_menu", style=random_style()))]]),
        )


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    msg = update.effective_message
    if not user or not msg:
        return
    record_user(user.id)

    step = context.user_data.get("step")
    if not step:
        return
    if step == "wait_broadcast" and user.id != OWNER_ID:
        await msg.reply_text("Owner only.")
        return
    if not await is_user_allowed(user.id, context.bot):
        await msg.reply_text("Pehle kisi channel me khud aur bot ko Admin banao!")
        return

    admin_channels = await get_user_admin_channels(user.id, context.bot)

    if step == "wait_reactions":
        rows, flat = parse_reaction_rows(msg.text or "")
        if not flat:
            flat = extract_emojis(msg.text or "")
        if not flat:
            await msg.reply_text("Kam se kam 1 valid emoji bhejo (e.g. 💗 / 💗).")
            return
        state = load_state()
        state["reactions"] = flat
        save_state(state)
        context.user_data["step"] = None
        markup = (
            post_action_keyboard()
            if context.user_data.get("draft")
            else channel_help_menu(admin_channels)
        )
        await msg.reply_text(
            f"<blockquote>✅ <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴs ᴜᴘᴅᴀᴛᴇᴅ!</b>\n{' '.join(flat)}</blockquote>",
            parse_mode="HTML",
            reply_markup=markup,
        )
        return

    if step == "wait_post_reactions":
        rows, flat = parse_reaction_rows(msg.text or "")
        if not flat:
            flat = extract_emojis(msg.text or "")
        if not flat:
            await msg.reply_text("Valid emoji bhejo (e.g. 💗 / 💗 ya 🥵 / 😅 / 💗).")
            return
        draft = context.user_data.setdefault("draft", {})
        draft["reactions"] = True
        draft["custom_reactions"] = flat
        draft["reaction_rows"] = rows
        cid = str(context.user_data.get("react_target_cid") or "")
        context.user_data["step"] = None
        title = admin_channels.get(cid, "Channel")
        await msg.reply_text(
            f"<blockquote>✅ <b>ʀᴇᴀᴄᴛɪᴏɴs sᴇᴛ</b>\n• <b>{title}</b></blockquote>",
            parse_mode="HTML",
            reply_markup=confirm_channel_keyboard(cid),
        )
        return

    if step == "wait_content":
        draft = context.user_data.setdefault("draft", {})
        has_media = bool(msg.photo or msg.video or msg.animation)
        draft["sticker"] = msg.sticker.file_id if msg.sticker else None
        draft["photo"] = msg.photo[-1].file_id if msg.photo else None
        draft["video"] = msg.video.file_id if msg.video else None
        draft["animation"] = msg.animation.file_id if msg.animation else None
        draft["spoiler"] = bool(getattr(msg, "has_media_spoiler", False))
        draft["caption"] = msg.caption_html if has_media else (msg.text_html or "")
        await _prompt_buttons(msg, context)
        return

    if step == "wait_buttons":
        raw = (msg.text or "").strip()
        draft = context.user_data.setdefault("draft", {})
        draft["buttons"] = [] if raw.lower() == "skip" else parse_buttons(raw)
        await _prompt_reactions(msg, context)
        return

    if step == "wait_edit_link":
        chat_id, msg_id = parse_post_link(msg.text or "")
        if not chat_id or not msg_id:
            await msg.reply_text("Valid post link bhejo (e.g. https://t.me/c/1234567890/12).")
            return
        context.user_data["edit_target"] = (chat_id, msg_id)
        context.user_data["step"] = None
        await msg.reply_text("<blockquote>✏️ <b>ᴋʏᴀ ᴇᴅɪᴛ ᴋᴀʀɴᴀ ʜᴀɪ?</b></blockquote>", parse_mode="HTML", reply_markup=edit_type_keyboard())
        return

    target = context.user_data.get("edit_target")
    if step == "wait_edit_buttons" and target:
        chat_id, msg_id = target
        markup = rows_to_markup(parse_buttons(msg.text or ""))
        context.user_data["pending_edit"] = {"mode": "buttons", "markup": markup}
        context.user_data["step"] = None
        await msg.reply_text(
            f"<blockquote>🔘 <b>ʙᴜᴛᴛᴏɴs ᴇᴅɪᴛ ᴄᴏɴꜰɪʀᴍ ᴋᴀʀᴏ</b>\n• ᴛᴀʀɢᴇᴛ: <code>{chat_id}/{msg_id}</code></blockquote>",
            parse_mode="HTML",
            reply_markup=confirm_edit_keyboard(),
        )
        return

    if step == "wait_edit_media" and target and msg.photo:
        chat_id, msg_id = target
        context.user_data["pending_edit"] = {
            "mode": "media",
            "photo": msg.photo[-1].file_id,
            "caption": msg.caption_html or "",
        }
        context.user_data["step"] = None
        await msg.reply_text(
            f"<blockquote>🖼️ <b>ɪᴍɢ + ᴄᴀᴘᴛɪᴏɴ ᴇᴅɪᴛ ᴄᴏɴꜰɪʀᴍ ᴋᴀʀᴏ</b>\n• ᴛᴀʀɢᴇᴛ: <code>{chat_id}/{msg_id}</code></blockquote>",
            parse_mode="HTML",
            reply_markup=confirm_edit_keyboard(),
        )
        return

    if step == "wait_edit_caption" and target:
        chat_id, msg_id = target
        cap = msg.text_html or msg.caption_html or ""
        context.user_data["pending_edit"] = {"mode": "caption", "caption": cap}
        context.user_data["step"] = None
        await msg.reply_text(
            f"<blockquote>📝 <b>ᴄᴀᴘᴛɪᴏɴ ᴇᴅɪᴛ ᴄᴏɴꜰɪʀᴍ ᴋᴀʀᴏ</b>\n• ᴛᴀʀɢᴇᴛ: <code>{chat_id}/{msg_id}</code></blockquote>",
            parse_mode="HTML",
            reply_markup=confirm_edit_keyboard(),
        )
        return

    if step == "wait_broadcast":
        users: List[int] = load_state().get("users", [])
        sent = 0
        for uid in users:
            try:
                await context.bot.copy_message(chat_id=uid, from_chat_id=msg.chat_id, message_id=msg.message_id)
                sent += 1
            except TelegramError:
                pass
        context.user_data["step"] = None
        await msg.reply_text(
            f"<blockquote>📣 <b>ʙʀᴏᴀᴅᴄᴀsᴛ ᴅᴏɴᴇ: {sent}/{len(users)}</b></blockquote>",
            parse_mode="HTML",
            reply_markup=channel_help_menu(admin_channels),
        )
