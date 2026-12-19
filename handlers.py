from datetime import datetime, timezone
import json
import os
from typing import Any, Dict, List
from telegram import ChatMemberUpdated, ReactionTypeEmoji, Update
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
    fsub_keyboard,
    post_action_keyboard,
    saved_posts_keyboard,
    yes_no_keyboard,
)
from parser import parse_buttons, rows_to_markup


def load_state() -> Dict[str, Any]:
    if not os.path.exists(STATE_FILE):
        return {"users": [], "admin_channels": {}, "saved_posts": []}
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            data.setdefault("users", [])
            data.setdefault("admin_channels", {})
            data.setdefault("saved_posts", [])
            return data
    except Exception:
        return {"users": [], "admin_channels": {}, "saved_posts": []}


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
        await send_log_page(context, "ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ (ᴀᴜᴛᴏ)", cmu.from_user, f"• ᴄʜᴀɴɴᴇʟ: <b>{cmu.chat.title}</b> (<code>{cmu.chat.id}</code>)")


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
        await q.message.reply_text(_menu_caption(admin_channels), parse_mode="HTML", reply_markup=channel_help_menu(admin_channels))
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
            reply_markup=yes_no_keyboard("opt_notify"),
        )
        await q.answer()
        return

    if data.startswith("opt_notify:"):
        notify = data.endswith(":yes")
        context.user_data.setdefault("draft", {})["notify"] = notify
        context.user_data["step"] = "wait_content"
        await q.message.reply_text(
            "<blockquote>🖼️ <b>ɪᴍɢ + ᴄᴀᴘᴛɪᴏɴ ʏᴀ ᴏɴʟʏ ᴄᴀᴘᴛɪᴏɴ ʙʜᴇᴊᴏ:</b></blockquote>",
            parse_mode="HTML",
        )
        await q.answer()
        return

    if data.startswith("opt_react:"):
        react = data.endswith(":yes")
        draft = context.user_data.setdefault("draft", {})
        draft["reactions"] = react
        await q.message.reply_text(
            "<blockquote>📌 <b>ᴄᴏɴꜰɪʀᴍ ᴋᴀʀᴏ: ᴄʜᴀɴɴᴇʟ ᴍᴇ ᴘɪɴ ᴋᴀʀɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ?</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_pin"),
        )
        await q.answer()
        return

    if data.startswith("opt_pin:"):
        pin = data.endswith(":yes")
        draft = context.user_data.setdefault("draft", {})
        draft["pin"] = pin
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
        context.user_data["step"] = "wait_content"
        await q.message.reply_text("<blockquote>✏️ <b>ɴᴀʏᴀ ɪᴍɢ + ᴄᴀᴘᴛɪᴏɴ ʏᴀ ᴄᴀᴘᴛɪᴏɴ ʙʜᴇᴊᴏ:</b></blockquote>", parse_mode="HTML")
        await q.answer()
        return

    if data == "send_post":
        draft = context.user_data.get("draft")
        if not draft or not admin_channels:
            await q.answer("Draft ya admin channel missing hai.", show_alert=True)
            return

        markup = rows_to_markup(draft.get("buttons", []))
        for cid_str in admin_channels:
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

            if draft.get("reactions"):
                try:
                    await context.bot.set_message_reaction(
                        chat_id=cid,
                        message_id=sent.message_id,
                        reaction=[ReactionTypeEmoji(e) for e in DEFAULT_REACTIONS],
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

        context.user_data["draft"] = None
        await q.message.reply_text("<blockquote>🚀 <b>ᴘᴏsᴛ sᴇɴᴛ!</b></blockquote>", parse_mode="HTML", reply_markup=channel_help_menu(admin_channels))
        await q.answer("Sent!")
        return

    if data == "start_broadcast":
        context.user_data["step"] = "wait_broadcast"
        await q.message.reply_text("<blockquote>📣 <b>ᴘʀɪᴠᴀᴛᴇ ʙʀᴏᴀᴅᴄᴀsᴛ ᴍᴇssᴀɢᴇ ʙʜᴇᴊᴏ:</b></blockquote>", parse_mode="HTML")
        await q.answer()
        return

    if data in ("menu_guide", "menu_cmds"):
        await q.answer("Create post -> Notify -> Content -> Buttons -> Reactions -> Pin -> Save/Send", show_alert=True)


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    msg = update.effective_message
    if not user or not msg:
        return
    record_user(user.id)
    if user.id != OWNER_ID:
        return

    step = context.user_data.get("step")
    if step == "wait_content":
        draft = context.user_data.setdefault("draft", {})
        draft["photo"] = msg.photo[-1].file_id if msg.photo else None
        draft["caption"] = msg.caption_html if msg.photo else (msg.text_html or "")
        context.user_data["step"] = "wait_buttons"
        await msg.reply_text(
            "<blockquote>"
            "🔘 <b>ʙᴜᴛᴛᴏɴs ʙʜᴇᴊᴏ</b> (ʏᴀ <code>skip</code>)\n"
            "<code>Button text - https://t.me/Link &amp;&amp; Btn2 - popup: Alert</code>"
            "</blockquote>",
            parse_mode="HTML",
        )
        return

    if step == "wait_buttons":
        raw = (msg.text or "").strip()
        draft = context.user_data.setdefault("draft", {})
        draft["buttons"] = [] if raw.lower() == "skip" else parse_buttons(raw)
        context.user_data["step"] = None
        await msg.reply_text(
            "<blockquote>✨ <b>ʀᴇᴀᴄᴛɪᴏɴ ᴀᴅᴅ ᴋᴀʀɴᴀ ʜᴀɪ ʏᴀ ɴʜɪ? (6 ʀᴇᴀᴄᴛɪᴏɴs)</b></blockquote>",
            parse_mode="HTML",
            reply_markup=yes_no_keyboard("opt_react"),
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
        await msg.reply_text(f"<blockquote>📣 <b>ʙʀᴏᴀᴅᴄᴀsᴛ ᴅᴏɴᴇ: {sent}/{len(users)}</b></blockquote>", parse_mode="HTML")
