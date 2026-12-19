from datetime import datetime, timezone
import json
import os
from typing import Any, Dict, List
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
    MONGO_URI,
    OWNER_ID,
    SEED_ADMIN_CHANNELS,
    START_IMAGE,
    STATE_FILE,
)
from keyboards import (
    button_step_keyboard,
    channel_help_menu,
    edit_type_keyboard,
    fsub_keyboard,
    input_back_keyboard,
    post_action_keyboard,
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
    random_style,
    rows_to_markup,
)

FULL_GUIDE_TEXT = (
    "<blockquote>"
    "📘 <b>ꜰᴜʟʟ ɢᴜɪᴅᴇ — ɴᴏᴠᴀ ꜰᴡᴅ ʙᴏᴛ</b>\n\n"
    "1️⃣ <b>ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ</b>: ʙᴏᴛ ᴋᴏ ᴄʜᴀɴɴᴇʟ ᴍᴇ ᴀᴅᴍɪɴ ʙᴀɴᴀᴏ -> ᴀᴜᴛᴏ-ᴅᴇᴛᴇᴄᴛ ʜᴏɢᴀ.\n"
    "2️⃣ <b>ᴄʀᴇᴀᴛᴇ ᴘᴏsᴛs</b>: ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴ -> ɪᴍɢ+ᴄᴀᴘᴛɪᴏɴ / ᴄᴀᴘᴛɪᴏɴ -> ʙᴜᴛᴛᴏɴs -> ʀᴇᴀᴄᴛɪᴏɴ -> ᴘɪɴ -> sᴀᴠᴇ/sᴇɴᴅ.\n"
    "3️⃣ <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ (/setreact)</b>: <code>😍 💗\n🌚 😡</code>\n"
    "4️⃣ <b>ʙᴜᴛᴛᴏɴs</b>: <code>Label - https://t.me/link &amp;&amp; Btn2 - popup: Alert</code>\n"
    "5️⃣ <b>ᴇᴅɪᴛ ᴀʟʟ ᴘᴏsᴛ</b>: ᴘᴏsᴛ ʟɪɴᴋ ʙʜᴇᴊᴏ -> ʙᴜᴛᴛᴏɴs / ɪᴍɢ+ᴄᴀᴘᴛɪᴏɴ / ᴄᴀᴘᴛɪᴏɴ.\n"
    "6️⃣ <b>sᴛᴀᴛs (/stat)</b>: ᴜsᴇʀs, ᴀᴅᴍɪɴ ᴄʜᴀɴɴᴇʟs, sᴀᴠᴇᴅ ᴘᴏsᴛs &amp; sᴇɴᴛ ᴄᴏᴜɴᴛ.\n"
    "</blockquote>"
)

BUTTON_STEP_GUIDE = (
    "<blockquote>"
    "🔘 <b>ʙᴜᴛᴛᴏɴs ɢᴜɪᴅᴇ (ᴀᴜᴛᴏ ʀᴀɴᴅᴏᴍ ᴄᴏʟᴏʀ)</b>\n"
    "• sɪɴɢʟᴇ: <code>Button - https://t.me/Link</code>\n"
    "• sᴀᴍᴇ ʀᴏᴡ: <code>Btn1 - https://t.me/A &amp;&amp; Btn2 - https://t.me/B</code>\n"
    "• ᴘᴏᴘᴜᴘ: <code>Alert - popup: Text here</code>\n"
    "• ᴇᴍᴏᴊɪ ʙᴛɴ: <code>😍 💗</code>\n"
    "• ɴᴇᴡ ʟɪɴᴇ = ɴᴇᴡ ʀᴏᴡ (ᴋɪᴛɴᴇ ʙʜɪ ʀᴏᴡs/ʙᴛɴs)\n"
    "</blockquote>"
)

REACTION_STEP_GUIDE = (
    "<blockquote>"
    "✨ <b>ʀᴇᴀᴄᴛɪᴏɴs ɢᴜɪᴅᴇ (ᴜɴʟɪᴍɪᴛᴇᴅ)</b>\n"
    "• ᴀᴜᴛᴏ ʀᴇᴀᴄᴛ ᴍᴇ ᴄᴜʀʀᴇɴᴛ ᴄʜᴏɪᴄᴇ: <b>{current}</b>\n"
    "• ᴋʜᴜᴅᴋɪ ᴄʜᴏɪᴄᴇ: <code>🎭 ᴄᴜsᴛᴏᴍ ʀᴇᴀᴄᴛ</code> ʏᴀ <code>/setreact</code>\n"
    "• ꜰᴏʀᴍᴀᴛ: <code>😍 💗\n🌚 😡</code>\n"
    "</blockquote>"
)

_MONGO_COLLECTION = None


def _get_mongo_collection():
    global _MONGO_COLLECTION
    if not MONGO_URI:
        return None
    if _MONGO_COLLECTION is not None:
        return _MONGO_COLLECTION
    try:
        from pymongo import MongoClient

        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        _MONGO_COLLECTION = client["nova_fwd_bot"]["state"]
        return _MONGO_COLLECTION
    except Exception:
        return None


def load_state() -> Dict[str, Any]:
    default = {
        "users": [],
        "admin_channels": dict(SEED_ADMIN_CHANNELS),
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
                merged["admin_channels"] = {**SEED_ADMIN_CHANNELS, **merged.get("admin_channels", {})}
                return merged
        except Exception:
            pass

    if not os.path.exists(STATE_FILE):
        return default
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            merged = {**default, **data}
            merged["admin_channels"] = {**SEED_ADMIN_CHANNELS, **merged.get("admin_channels", {})}
            return merged
    except Exception:
        return default


def save_state(state: Dict[str, Any]) -> None:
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
    return dict(load_state().get("admin_channels", {}))


def set_admin_channel(chat_id: int, title: str, is_admin: bool) -> None:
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
    channels: Dict[str, str] = dict(state.get("admin_channels", {}))
    me = await bot.get_me()
    updated: Dict[str, str] = {}

    for cid_str, title in channels.items():
        try:
            cid = int(cid_str)
            chat = await bot.get_chat(cid)
            member = await bot.get_chat_member(cid, me.id)
            if member.status in ("administrator", "creator"):
                updated[str(cid)] = chat.title or title
        except TelegramError:
            continue

    state["admin_channels"] = updated
    save_state(state)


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


async def _prompt_content(message, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["step"] = "wait_content"
    await message.reply_text(
        "<blockquote>🖼️ <b>ɪᴍɢ + ᴄᴀᴘᴛɪᴏɴ ʏᴀ ᴏɴʟʏ ᴄᴀᴘᴛɪᴏɴ ʙʜᴇᴊᴏ:</b></blockquote>",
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

    admin_channels = get_admin_channels()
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
    if not user or user.id != OWNER_ID:
        return
    current = " ".join(load_state().get("reactions", DEFAULT_REACTIONS))
    context.user_data["step"] = "wait_reactions"
    await update.effective_message.reply_text(
        f"<blockquote>🎭 <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ sᴇᴛᴛᴇʀ</b>\n• ᴄᴜʀʀᴇɴᴛ: <b>{current}</b>\n<code>😍 💗\n🌚 😡</code></blockquote>",
        parse_mode="HTML",
        reply_markup=input_back_keyboard("back_menu"),
    )


async def on_my_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cmu: ChatMemberUpdated = update.my_chat_member
    if not cmu or cmu.chat.type != "channel":
        return
    is_admin = cmu.new_chat_member.status in ("administrator", "creator")
    set_admin_channel(cmu.chat.id, cmu.chat.title or str(cmu.chat.id), is_admin)
    if is_admin:
        admin_channels = get_admin_channels()
        try:
            await context.bot.send_message(
                chat_id=OWNER_ID,
                text=_menu_caption(admin_channels) + f"\n✅ <b>{cmu.chat.title}</b> ᴍᴇ ᴀᴅᴍɪɴ ʜᴏ ɢᴀʏᴀ!",
                parse_mode="HTML",
                reply_markup=channel_help_menu(admin_channels),
            )
        except TelegramError:
            pass
        await send_log_page(context, "ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ (ᴀᴜᴛᴏ)", cmu.from_user, f"• ᴄʜᴀɴɴᴇʟ: <b>{cmu.chat.title}</b>")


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
        draft = context.user_data.get("draft", {})
        parts = data.split(":")
        r_i, c_i = int(parts[1]), int(parts[2])
        rows = draft.get("buttons", [])
        popup_text = rows[r_i][c_i].get("popup", "Info")
        await q.answer(popup_text, show_alert=True)
        return

    if user.id != OWNER_ID:
        await q.answer("Owner only.", show_alert=True)
        return

    admin_channels = get_admin_channels()

    if data == "back_menu":
        context.user_data["step"] = None
        await q.message.reply_text(_menu_caption(admin_channels), parse_mode="HTML", reply_markup=channel_help_menu(admin_channels))
        await q.answer()
        return

    if data == "back_notify":
        context.user_data["step"] = None
        await q.message.reply_text(
            "<blockquote>🔔 <b>sᴀʙᴋᴏ ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴ ʙʜᴇᴊɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_notify", "back_menu"),
        )
        await q.answer()
        return

    if data == "back_content":
        await _prompt_content(q.message, context)
        await q.answer()
        return

    if data == "back_buttons":
        await _prompt_buttons(q.message, context)
        await q.answer()
        return

    if data == "back_react":
        await _prompt_reactions(q.message, context)
        await q.answer()
        return

    if data == "back_pin":
        context.user_data["step"] = None
        await q.message.reply_text(
            "<blockquote>📌 <b>ᴄᴏɴꜰɪʀᴍ ᴋᴀʀᴏ: ᴄʜᴀɴɴᴇʟ ᴍᴇ ᴘɪɴ ᴋᴀʀɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_pin", "back_react"),
        )
        await q.answer()
        return

    if data == "back_post_actions":
        await q.message.reply_text(
            "<blockquote>💾 <b>sᴀᴠᴇ ᴘᴏsᴛ ʏᴀ sᴇɴᴅ ᴘᴏsᴛ ᴄʜᴜɴᴏ:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=post_action_keyboard(),
        )
        await q.answer()
        return

    if data == "show_btn_guide":
        await q.message.reply_text(BUTTON_STEP_GUIDE, parse_mode="HTML", reply_markup=button_step_keyboard())
        await q.answer()
        return

    if data == "skip_buttons":
        context.user_data.setdefault("draft", {})["buttons"] = []
        await _prompt_reactions(q.message, context)
        await q.answer("Skipped")
        return

    if data == "show_react_guide":
        current = " ".join(load_state().get("reactions", DEFAULT_REACTIONS)) or "—"
        await q.message.reply_text(REACTION_STEP_GUIDE.format(current=current), parse_mode="HTML", reply_markup=reaction_step_keyboard())
        await q.answer()
        return

    if data == "show_stats":
        await q.message.reply_text(_stats_text(), parse_mode="HTML", reply_markup=stats_keyboard())
        await q.answer()
        return

    if data == "full_guide":
        await q.message.reply_text(
            FULL_GUIDE_TEXT,
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[make_button(Btn("⬅️ ʙᴀᴄᴋ", callback_data="back_menu", style=random_style()))]]),
        )
        await q.answer()
        return

    if data == "set_auto_reactions":
        current = " ".join(load_state().get("reactions", DEFAULT_REACTIONS))
        context.user_data["step"] = "wait_reactions"
        await q.message.reply_text(
            f"<blockquote>🎭 <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ sᴇᴛᴛᴇʀ</b>\n• ᴄᴜʀʀᴇɴᴛ: <b>{current}</b>\n<code>😍 💗\n🌚 😡</code></blockquote>",
            parse_mode="HTML",
            reply_markup=input_back_keyboard("back_menu"),
        )
        await q.answer()
        return

    if data == "create_post":
        if not admin_channels:
            await q.answer("Pehle kisi channel me bot ko Admin banao!", show_alert=True)
            return
        context.user_data["draft"] = {"reactions": False, "pin": False, "notify": True, "buttons": []}
        context.user_data["step"] = None
        await q.message.reply_text(
            "<blockquote>🔔 <b>sᴀʙᴋᴏ ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴ ʙʜᴇᴊɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_notify", "back_menu"),
        )
        await q.answer()
        return

    if data.startswith("opt_notify:"):
        context.user_data.setdefault("draft", {})["notify"] = data.endswith(":yes")
        await _prompt_content(q.message, context)
        await q.answer()
        return

    if data.startswith("opt_react:"):
        context.user_data.setdefault("draft", {})["reactions"] = data.endswith(":yes")
        await q.message.reply_text(
            "<blockquote>📌 <b>ᴄᴏɴꜰɪʀᴍ ᴋᴀʀᴏ: ᴄʜᴀɴɴᴇʟ ᴍᴇ ᴘɪɴ ᴋᴀʀɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_pin", "back_react"),
        )
        await q.answer()
        return

    if data.startswith("opt_pin:"):
        context.user_data.setdefault("draft", {})["pin"] = data.endswith(":yes")
        await q.message.reply_text(
            "<blockquote>💾 <b>sᴀᴠᴇ ᴘᴏsᴛ ʏᴀ sᴇɴᴅ ᴘᴏsᴛ ᴄʜᴜɴᴏ:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=post_action_keyboard(),
        )
        await q.answer()
        return

    if data == "save_post":
        draft = context.user_data.get("draft")
        if not draft:
            await q.answer("Draft empty hai.", show_alert=True)
            return
        state = load_state()
        state["saved_posts"].append(dict(draft))
        save_state(state)
        await q.message.reply_text("<blockquote>✅ <b>ᴘᴏsᴛ sᴀᴠᴇᴅ!</b></blockquote>", parse_mode="HTML", reply_markup=channel_help_menu(admin_channels))
        await q.answer("Saved!")
        return

    if data == "my_posts":
        posts = load_state().get("saved_posts", [])
        if not posts:
            await q.answer("Koi saved post nahi hai.", show_alert=True)
            return
        await q.message.reply_text("<blockquote>🗂️ <b>sᴀᴠᴇᴅ ᴘᴏsᴛs</b></blockquote>", parse_mode="HTML", reply_markup=saved_posts_keyboard(posts))
        await q.answer()
        return

    if data.startswith("load_post:"):
        idx = int(data.split(":", 1)[1])
        posts = load_state().get("saved_posts", [])
        if 0 <= idx < len(posts):
            context.user_data["draft"] = dict(posts[idx])
            await q.message.reply_text("<blockquote>📄 <b>ᴘᴏsᴛ ʟᴏᴀᴅᴇᴅ</b></blockquote>", parse_mode="HTML", reply_markup=post_action_keyboard())
        await q.answer()
        return

    if data == "edit_draft":
        await _prompt_content(q.message, context)
        await q.answer()
        return

    if data == "pick_send_target":
        if not context.user_data.get("draft") or not admin_channels:
            await q.answer("Draft ya admin channel missing hai.", show_alert=True)
            return
        await q.message.reply_text(
            "<blockquote>📤 <b>ᴋɪs ᴄʜᴀɴɴᴇʟ ᴍᴇ sᴇɴᴅ ᴋᴀʀɴᴀ ʜᴀɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=send_target_keyboard(admin_channels),
        )
        await q.answer()
        return

    if data.startswith("send_to:"):
        target = data.split(":", 1)[1]
        draft = context.user_data.get("draft")
        if not draft:
            await q.answer("Draft missing hai.", show_alert=True)
            return
        targets = list(admin_channels.keys()) if target == "ALL" else [target]
        markup = rows_to_markup(draft.get("buttons", []))
        active_reactions = load_state().get("reactions", DEFAULT_REACTIONS)

        for cid_str in targets:
            cid = int(cid_str)
            if draft.get("photo"):
                sent = await context.bot.send_photo(
                    chat_id=cid,
                    photo=draft["photo"],
                    caption=draft.get("caption") or "",
                    parse_mode="HTML",
                    reply_markup=markup,
                    disable_notification=not draft.get("notify", True),
                )
            else:
                sent = await context.bot.send_message(
                    chat_id=cid,
                    text=draft.get("caption") or "",
                    parse_mode="HTML",
                    reply_markup=markup,
                    disable_notification=not draft.get("notify", True),
                )

            if draft.get("reactions") and active_reactions:
                try:
                    await context.bot.set_message_reaction(
                        chat_id=cid,
                        message_id=sent.message_id,
                        reaction=[ReactionTypeEmoji(e) for e in active_reactions],
                    )
                except TelegramError:
                    pass

            if draft.get("pin"):
                try:
                    await context.bot.pin_chat_message(chat_id=cid, message_id=sent.message_id, disable_notification=True)
                except TelegramError:
                    pass

            increment_sent_count(1)

        context.user_data["draft"] = None
        await q.message.reply_text("<blockquote>🚀 <b>ᴘᴏsᴛ sᴇɴᴛ!</b></blockquote>", parse_mode="HTML", reply_markup=channel_help_menu(admin_channels))
        await q.answer("Sent!")
        return

    if data == "edit_post_link":
        context.user_data["step"] = "wait_edit_link"
        await q.message.reply_text(
            "<blockquote>✏️ <b>ᴇᴅɪᴛ ᴀʟʟ ᴘᴏsᴛ</b>\nᴊɪs ᴘᴏsᴛ ᴋᴏ ᴇᴅɪᴛ ᴋᴀʀɴᴀ ʜᴀɪ ᴜsᴋᴀ ʟɪɴᴋ ʙʜᴇᴊᴏ:</blockquote>",
            parse_mode="HTML",
            reply_markup=input_back_keyboard("back_menu"),
        )
        await q.answer()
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
        await q.message.reply_text(prompts[mode], parse_mode="HTML", reply_markup=input_back_keyboard("back_menu"))
        await q.answer()
        return

    if data == "start_broadcast":
        context.user_data["step"] = "wait_broadcast"
        await q.message.reply_text(
            "<blockquote>📣 <b>ᴘʀɪᴠᴀᴛᴇ ʙʀᴏᴀᴅᴄᴀsᴛ ᴍᴇssᴀɢᴇ ʙʜᴇᴊᴏ:</b></blockquote>",
            parse_mode="HTML",
            reply_markup=input_back_keyboard("back_menu"),
        )
        await q.answer()
        return

    if data in ("menu_guide", "menu_cmds"):
        await q.message.reply_text(
            FULL_GUIDE_TEXT,
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[make_button(Btn("⬅️ ʙᴀᴄᴋ", callback_data="back_menu", style=random_style()))]]),
        )
        await q.answer()


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    msg = update.effective_message
    if not user or not msg:
        return
    record_user(user.id)
    if user.id != OWNER_ID:
        return

    step = context.user_data.get("step")

    if step == "wait_reactions":
        emojis = extract_emojis(msg.text or "")
        if not emojis:
            await msg.reply_text("Kam se kam 1 valid emoji bhejo (e.g. 😍 💗).")
            return
        state = load_state()
        state["reactions"] = emojis
        save_state(state)
        context.user_data["step"] = None
        await msg.reply_text(
            f"<blockquote>✅ <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴs ᴜᴘᴅᴀᴛᴇᴅ!</b>\n{' '.join(emojis)}</blockquote>",
            parse_mode="HTML",
            reply_markup=channel_help_menu(get_admin_channels()),
        )
        return

    if step == "wait_content":
        draft = context.user_data.setdefault("draft", {})
        draft["photo"] = msg.photo[-1].file_id if msg.photo else None
        draft["caption"] = msg.caption_html if msg.photo else (msg.text_html or "")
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
        await context.bot.edit_message_reply_markup(chat_id=chat_id, message_id=msg_id, reply_markup=markup)
        context.user_data["step"] = None
        await msg.reply_text("<blockquote>✅ <b>ʙᴜᴛᴛᴏɴs ᴜᴘᴅᴀᴛᴇᴅ!</b></blockquote>", parse_mode="HTML", reply_markup=channel_help_menu(get_admin_channels()))
        return

    if step == "wait_edit_media" and target and msg.photo:
        chat_id, msg_id = target
        media = InputMediaPhoto(media=msg.photo[-1].file_id, caption=msg.caption_html or "", parse_mode="HTML")
        await context.bot.edit_message_media(chat_id=chat_id, message_id=msg_id, media=media)
        context.user_data["step"] = None
        await msg.reply_text("<blockquote>✅ <b>ɪᴍɢ + ᴄᴀᴘᴛɪᴏɴ ᴜᴘᴅᴀᴛᴇᴅ!</b></blockquote>", parse_mode="HTML", reply_markup=channel_help_menu(get_admin_channels()))
        return

    if step == "wait_edit_caption" and target:
        chat_id, msg_id = target
        cap = msg.text_html or msg.caption_html or ""
        try:
            await context.bot.edit_message_caption(chat_id=chat_id, message_id=msg_id, caption=cap, parse_mode="HTML")
        except TelegramError:
            await context.bot.edit_message_text(chat_id=chat_id, message_id=msg_id, text=cap, parse_mode="HTML")
        context.user_data["step"] = None
        await msg.reply_text("<blockquote>✅ <b>ᴄᴀᴘᴛɪᴏɴ ᴜᴘᴅᴀᴛᴇᴅ!</b></blockquote>", parse_mode="HTML", reply_markup=channel_help_menu(get_admin_channels()))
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
            reply_markup=channel_help_menu(get_admin_channels()),
        )
