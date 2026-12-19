from datetime import datetime, timezone
import json
import os
from typing import Any, Dict, List
from telegram import ChatMemberUpdated, InlineKeyboardMarkup, InputMediaPhoto, ReactionTypeEmoji, Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes
from config import (
    BOT_USERNAME,
    DEFAULT_REACTIONS,
    FSUB_CHANNELS,
    LOG_GROUP_ID,
    OWNER_ID,
    START_IMAGE,
    STATE_FILE,
)
from keyboards import (
    channel_help_menu,
    edit_type_keyboard,
    fsub_keyboard,
    input_back_keyboard,
    post_action_keyboard,
    saved_posts_keyboard,
    send_target_keyboard,
    stats_keyboard,
    yes_no_keyboard,
)
from parser import Btn, extract_emojis, make_button, parse_buttons, parse_post_link, random_style, rows_to_markup

FULL_GUIDE_TEXT = (
    "<blockquote>"
    "📘 <b>ꜰᴜʟʟ ɢᴜɪᴅᴇ — ɴᴏᴠᴀ ꜰᴡᴅ ʙᴏᴛ</b>\n\n"
    "1️⃣ <b>ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ</b>: ʙᴏᴛ ᴋᴏ ᴄʜᴀɴɴᴇʟ ᴍᴇ ᴀᴅᴍɪɴ ʙᴀɴᴀᴏ -> ᴀᴜᴛᴏ-ᴅᴇᴛᴇᴄᴛ ʜᴏɢᴀ.\n"
    "2️⃣ <b>ᴄʀᴇᴀᴛᴇ ᴘᴏsᴛs</b>: ɴᴏᴛɪꜰɪᴄᴀᴛɪᴏɴ -> ɪᴍɢ+ᴄᴀᴘᴛɪᴏɴ / ᴄᴀᴘᴛɪᴏɴ -> ʙᴜᴛᴛᴏɴs -> ʀᴇᴀᴄᴛɪᴏɴ -> ᴘɪɴ -> sᴀᴠᴇ/sᴇɴᴅ.\n"
    "3️⃣ <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ (/setreact)</b>: ᴋʜᴜᴅᴋɪ ᴄʜᴏɪᴄᴇ ᴋᴇ ᴇᴍᴏᴊɪs sᴇᴛ ᴋᴀʀᴏ:\n"
    "   <code>😍 💗\n   🌚 😡</code>\n"
    "4️⃣ <b>ʙᴜᴛᴛᴏɴ ꜰᴏʀᴍᴀᴛ (ᴜɴʟɪᴍɪᴛᴇᴅ)</b>:\n"
    "   • <code>Label - https://t.me/link &amp;&amp; Btn2 - https://t.me/link</code>\n"
    "   • <code>Alert - popup: Text here</code>\n"
    "   • <code>😍 💗</code> (ᴇᴍᴏᴊɪ-ᴏɴʟʏ ʙᴜᴛᴛᴏɴ)\n"
    "   • ɴᴇᴡ ʟɪɴᴇ = ɴᴇᴡ ʀᴏᴡ (ᴋɪᴛɴᴇ ʙʜɪ ʀᴏᴡs/ʙᴜᴛᴛᴏɴs)\n"
    "5️⃣ <b>ᴇᴅɪᴛ ᴀʟʟ ᴘᴏsᴛ</b>: ᴘᴏsᴛ ʟɪɴᴋ ʙʜᴇᴊᴏ -> ʙᴜᴛᴛᴏɴs / ɪᴍɢ+ᴄᴀᴘᴛɪᴏɴ / ᴄᴀᴘᴛɪᴏɴ ᴇᴅɪᴛ ᴋᴀʀᴏ.\n"
    "6️⃣ <b>sᴛᴀᴛs (/stat)</b>: ᴜsᴇʀs, ᴀᴅᴍɪɴ ᴄʜᴀɴɴᴇʟs, sᴀᴠᴇᴅ ᴘᴏsᴛs &amp; sᴇɴᴛ ᴄᴏᴜɴᴛ.\n"
    "</blockquote>"
)


def load_state() -> Dict[str, Any]:
    if not os.path.exists(STATE_FILE):
        return {
            "users": [],
            "admin_channels": {},
            "saved_posts": [],
            "sent_count": 0,
            "reactions": list(DEFAULT_REACTIONS),
        }
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            data.setdefault("users", [])
            data.setdefault("admin_channels", {})
            data.setdefault("saved_posts", [])
            data.setdefault("sent_count", 0)
            data.setdefault("reactions", list(DEFAULT_REACTIONS))
            return data
    except Exception:
        return {
            "users": [],
            "admin_channels": {},
            "saved_posts": [],
            "sent_count": 0,
            "reactions": list(DEFAULT_REACTIONS),
        }


def save_state(state: Dict[str, Any]) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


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


async def is_fsub_ok(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    if not user or user.id == OWNER_ID:
        return True
    for ch in FSUB_CHANNELS:
        try:
            member = await context.bot.get_chat_member(f"@{ch['username']}", user.id)
            if member.status in ("left", "kicked"):
                return False
        except TelegramError:
            return False
    return True


def _menu_caption(admin_channels: Dict[str, str]) -> str:
    count = len(admin_channels)
    return (
        "<blockquote>"
        "✨ <b>ɴᴏᴠᴀ ᴄʜᴀɴɴᴇʟ ʜᴇʟᴘ</b>\n"
        f"• ᴀᴅᴍɪɴ ᴄʜᴀɴɴᴇʟs: <b>{count}</b>\n"
        "• ᴄʀᴇᴀᴛᴇ ᴘᴏsᴛs, ʀᴇᴀᴄᴛɪᴏɴs, ᴘɪɴ &amp; sᴀᴠᴇ\n"
        "• ꜰᴜᴛᴜʀᴇ-ᴇᴅɪᴛᴀʙʟᴇ ᴍᴏᴅᴜʟᴀʀ ʙᴏᴛ"
        "</blockquote>"
    )


def _stats_text() -> str:
    state = load_state()
    users_count = len(state.get("users", []))
    channels_count = len(state.get("admin_channels", {}))
    saved_count = len(state.get("saved_posts", []))
    sent_count = int(state.get("sent_count", 0))
    reactions_preview = " ".join(state.get("reactions", DEFAULT_REACTIONS))
    return (
        "<blockquote>"
        "📊 <b>ʙᴏᴛ sᴛᴀᴛs</b>\n"
        f"• ᴛᴏᴛᴀʟ ᴜsᴇʀs: <b>{users_count}</b>\n"
        f"• ᴀᴅᴍɪɴ ᴄʜᴀɴɴᴇʟs: <b>{channels_count}</b>\n"
        f"• sᴀᴠᴇᴅ ᴘᴏsᴛs: <b>{saved_count}</b>\n"
        f"• ᴛᴏᴛᴀʟ sᴇɴᴛ ᴄᴏᴜɴᴛs: <b>{sent_count}</b>\n"
        f"• ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴs: <b>{reactions_preview}</b>"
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
        "<blockquote>"
        "🔘 <b>ʙᴜᴛᴛᴏɴs ʙʜᴇᴊᴏ</b> (ʏᴀ <code>skip</code>)\n"
        "• <code>Button text - https://t.me/Link &amp;&amp; Btn2 - popup: Alert</code>\n"
        "• <code>😍 💗</code>\n"
        "• <code>🌚 😡</code>"
        "</blockquote>",
        parse_mode="HTML",
        reply_markup=input_back_keyboard("back_content"),
    )


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    msg = update.effective_message
    if not user or not msg:
        return
    record_user(user.id)
    if not await is_fsub_ok(update, context):
        await msg.reply_text(
            "<blockquote>🔒 <b>ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪʙᴇ</b></blockquote>",
            parse_mode="HTML",
            reply_markup=fsub_keyboard(),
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
    await update.effective_message.reply_text(
        _stats_text(),
        parse_mode="HTML",
        reply_markup=stats_keyboard(),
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
    if not user or user.id != OWNER_ID:
        return
    current = " ".join(load_state().get("reactions", DEFAULT_REACTIONS))
    context.user_data["step"] = "wait_reactions"
    await update.effective_message.reply_text(
        "<blockquote>"
        "🎭 <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ sᴇᴛᴛᴇʀ</b>\n"
        f"• ᴄᴜʀʀᴇɴᴛ: <b>{current}</b>\n"
        "• ᴀᴘɴɪ ᴄʜᴏɪᴄᴇ ᴋᴇ ᴇᴍᴏᴊɪs ʙʜᴇᴊᴏ:\n"
        "<code>😍 💗\n🌚 😡</code>"
        "</blockquote>",
        parse_mode="HTML",
        reply_markup=input_back_keyboard("back_menu"),
    )


async def on_my_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cmu: ChatMemberUpdated = update.my_chat_member
    if not cmu or cmu.chat.type != "channel":
        return
    status = cmu.new_chat_member.status
    is_admin = status in ("administrator", "creator")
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
        await send_log_page(
            context,
            "ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ (ᴀᴜᴛᴏ)",
            cmu.from_user,
            f"• ᴄʜᴀɴɴᴇʟ: <b>{cmu.chat.title}</b>",
        )


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    user = q.from_user if q else None
    if not q or not user:
        return
    data = q.data or ""

    if data == "check_fsub":
        if await is_fsub_ok(update, context):
            await q.answer("Verified!")
            await start_cmd(update, context)
        else:
            await q.answer("Pehle saare channels join karo!", show_alert=True)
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
        await q.message.reply_text(
            _menu_caption(admin_channels),
            parse_mode="HTML",
            reply_markup=channel_help_menu(admin_channels),
        )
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
        context.user_data["step"] = None
        await q.message.reply_text(
            "<blockquote>✨ <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ ᴀᴅᴅ ᴋᴀʀɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_react", "back_buttons"),
        )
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
            "<blockquote>"
            "🎭 <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ sᴇᴛᴛᴇʀ</b>\n"
            f"• ᴄᴜʀʀᴇɴᴛ: <b>{current}</b>\n"
            "• ᴇᴍᴏᴊɪs ʙʜᴇᴊᴏ:\n"
            "<code>😍 💗\n🌚 😡</code>"
            "</blockquote>",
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
        await q.message.reply_text(
            "<blockquote>✅ <b>ᴘᴏsᴛ sᴀᴠᴇᴅ!</b></blockquote>",
            parse_mode="HTML",
            reply_markup=channel_help_menu(admin_channels),
        )
        await q.answer("Saved!")
        return

    if data == "my_posts":
        posts = load_state().get("saved_posts", [])
        if not posts:
            await q.answer("Koi saved post nahi hai.", show_alert=True)
            return
        await q.message.reply_text(
            "<blockquote>🗂️ <b>sᴀᴠᴇᴅ ᴘᴏsᴛs</b></blockquote>",
            parse_mode="HTML",
            reply_markup=saved_posts_keyboard(posts),
        )
        await q.answer()
        return

    if data.startswith("load_post:"):
        idx = int(data.split(":", 1)[1])
        posts = load_state().get("saved_posts", [])
        if 0 <= idx < len(posts):
            context.user_data["draft"] = dict(posts[idx])
            await q.message.reply_text(
                "<blockquote>📄 <b>ᴘᴏsᴛ ʟᴏᴀᴅᴇᴅ</b></blockquote>",
                parse_mode="HTML",
                reply_markup=post_action_keyboard(),
            )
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
                    await context.bot.pin_chat_message(
                        chat_id=cid,
                        message_id=sent.message_id,
                        disable_notification=True,
                    )
                except TelegramError:
                    pass

            increment_sent_count(1)

        context.user_data["draft"] = None
        await q.message.reply_text(
            "<blockquote>🚀 <b>ᴘᴏsᴛ sᴇɴᴛ!</b></blockquote>",
            parse_mode="HTML",
            reply_markup=channel_help_menu(admin_channels),
        )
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
        step_map = {
            "buttons": "wait_edit_buttons",
            "media": "wait_edit_media",
            "caption": "wait_edit_caption",
        }
        context.user_data["step"] = step_map[mode]
        prompts = {
            "buttons": "🔘 <b>ɴᴀʏᴇ ʙᴜᴛᴛᴏɴs ʙʜᴇᴊᴏ:</b>\n<code>Label - https://t.me/link</code>",
            "media": "🖼️ <b>ɴᴀʏɪ ɪᴍɢ + ᴄᴀᴘᴛɪᴏɴ ʙʜᴇᴊᴏ:</b>",
            "caption": "📝 <b>ɴᴀʏᴀ ᴄᴀᴘᴛɪᴏɴ ʙʜᴇᴊᴏ:</b>",
        }
        await q.message.reply_text(
            f"<blockquote>{prompts[mode]}</blockquote>",
            parse_mode="HTML",
            reply_markup=input_back_keyboard("back_menu"),
        )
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
        context.user_data["step"] = None
        await msg.reply_text(
            "<blockquote>✨ <b>ᴀᴜᴛᴏ ʀᴇᴀᴄᴛɪᴏɴ ᴀᴅᴅ ᴋᴀʀɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_react", "back_buttons"),
        )
        return

    if step == "wait_edit_link":
        chat_id, msg_id = parse_post_link(msg.text or "")
        if not chat_id or not msg_id:
            await msg.reply_text("Valid post link bhejo (e.g. https://t.me/c/1234567890/12).")
            return
        context.user_data["edit_target"] = (chat_id, msg_id)
        context.user_data["step"] = None
        await msg.reply_text(
            "<blockquote>✏️ <b>ᴋʏᴀ ᴇᴅɪᴛ ᴋᴀʀɴᴀ ʜᴀɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=edit_type_keyboard(),
        )
        return

    target = context.user_data.get("edit_target")
    if step == "wait_edit_buttons" and target:
        chat_id, msg_id = target
        markup = rows_to_markup(parse_buttons(msg.text or ""))
        await context.bot.edit_message_reply_markup(chat_id=chat_id, message_id=msg_id, reply_markup=markup)
        context.user_data["step"] = None
        await msg.reply_text(
            "<blockquote>✅ <b>ʙᴜᴛᴛᴏɴs ᴜᴘᴅᴀᴛᴇᴅ!</b></blockquote>",
            parse_mode="HTML",
            reply_markup=channel_help_menu(get_admin_channels()),
        )
        return

    if step == "wait_edit_media" and target and msg.photo:
        chat_id, msg_id = target
        media = InputMediaPhoto(media=msg.photo[-1].file_id, caption=msg.caption_html or "", parse_mode="HTML")
        await context.bot.edit_message_media(chat_id=chat_id, message_id=msg_id, media=media)
        context.user_data["step"] = None
        await msg.reply_text(
            "<blockquote>✅ <b>ɪᴍɢ + ᴄᴀᴘᴛɪᴏɴ ᴜᴘᴅᴀᴛᴇᴅ!</b></blockquote>",
            parse_mode="HTML",
            reply_markup=channel_help_menu(get_admin_channels()),
        )
        return

    if step == "wait_edit_caption" and target:
        chat_id, msg_id = target
        cap = msg.text_html or msg.caption_html or ""
        try:
            await context.bot.edit_message_caption(chat_id=chat_id, message_id=msg_id, caption=cap, parse_mode="HTML")
        except TelegramError:
            await context.bot.edit_message_text(chat_id=chat_id, message_id=msg_id, text=cap, parse_mode="HTML")
        context.user_data["step"] = None
        await msg.reply_text(
            "<blockquote>✅ <b>ᴄᴀᴘᴛɪᴏɴ ᴜᴘᴅᴀᴛᴇᴅ!</b></blockquote>",
            parse_mode="HTML",
            reply_markup=channel_help_menu(get_admin_channels()),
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
            reply_markup=channel_help_menu(get_admin_channels()),
        )
