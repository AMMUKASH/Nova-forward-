from datetime import datetime, timezone
import json
import os
from typing import Any, Dict, List, Set
from telegram import ChatMemberUpdated, InlineKeyboardMarkup, Update
from telegram.error import TelegramError
from telegram.ext import ContextTypes
from config import (
    BOT_USERNAME,
    DEFAULT_OPTS,
    FSUB_CHANNELS,
    LOG_GROUP_ID,
    OWNER_ID,
    START_IMAGE,
    STATE_FILE,
)
from keyboards import (
    channel_picker_keyboard,
    commands_keyboard,
    confirm_keyboard,
    dm_welcome_keyboard,
    fsub_keyboard,
    settings_keyboard,
    start_keyboard,
)
from parser import Btn, make_button, parse_buttons


def load_state() -> Dict[str, Any]:
    if not os.path.exists(STATE_FILE):
        return {"users": [], "channels": {}}
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            data.setdefault("users", [])
            data.setdefault("channels", {})
            return data
    except Exception:
        return {"users": [], "channels": {}}


def save_state(state: Dict[str, Any]) -> None:
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def record_user(user_id: int) -> None:
    state = load_state()
    if user_id not in state["users"]:
        state["users"].append(user_id)
        save_state(state)


def get_channels() -> Dict[str, str]:
    return dict(load_state().get("channels", {}))


def add_channel_entry(cid: str, title: str) -> None:
    state = load_state()
    state["channels"][cid] = title
    save_state(state)


async def send_log_page(
    context: ContextTypes.DEFAULT_TYPE,
    action: str,
    user: Any,
    extra: str = "",
) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    uname = f"@{user.username}" if getattr(user, "username", None) else "ɴᴏɴᴇ"
    uid = getattr(user, "id", "0")
    name = getattr(user, "full_name", "ᴜsᴇʀ")
    text = (
        "<blockquote>"
        f"📋 <b>ɴᴏᴠᴀ ʟᴏɢ ᴘᴀɢᴇ</b>\n"
        f"• ᴀᴄᴛɪᴏɴ: <b>{action}</b>\n"
        f"• ʙᴏᴛ: @{BOT_USERNAME}\n"
        f"• ᴜsᴇʀ: <b>{name}</b> ({uname})\n"
        f"• ᴜsᴇʀ ɪᴅ: <code>{uid}</code>\n"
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


def _get_opts(context: ContextTypes.DEFAULT_TYPE) -> Dict[str, bool]:
    return context.user_data.setdefault("opts", dict(DEFAULT_OPTS))


def _get_selected(context: ContextTypes.DEFAULT_TYPE) -> Set[str]:
    return context.user_data.setdefault("selected_channels", set())


def _start_caption() -> str:
    return (
        "<blockquote>"
        "✨ <b>ɴᴏᴠᴀ ꜰᴡᴅ &amp; ᴘᴏsᴛᴇʀ ʙᴏᴛ</b>\n"
        "• ᴍᴜʟᴛɪ-ᴄʜᴀɴɴᴇʟ ᴘᴏsᴛs + ᴄᴏʟᴏʀᴇᴅ ʙᴜᴛᴛᴏɴs\n"
        "• ᴅᴍ ᴡᴇʟᴄᴏᴍᴇ ᴏɴ ᴊᴏɪɴ / ʀᴇǫᴜᴇsᴛ\n"
        "• ᴘʀɪᴠᴀᴛᴇ ʙʀᴏᴀᴅᴄᴀsᴛ &amp; ꜰsᴜʙ ᴘʀᴏᴛᴇᴄᴛɪᴏɴ"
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
            "<blockquote>🔒 <b>ꜰᴏʀᴄᴇ sᴜʙsᴄʀɪʙᴇ</b>\nᴘᴇʜʟᴇ sᴀʙ ᴄʜᴀɴɴᴇʟs ᴊᴏɪɴ ᴋᴀʀᴏ, ᴘʜɪʀ ᴛʀʏ ᴀɢᴀɪɴ ᴅᴀʙᴀᴏ.</blockquote>",
            parse_mode="HTML",
            reply_markup=fsub_keyboard(),
        )
        return

    _get_selected(context)
    _get_opts(context)
    context.user_data["step"] = None

    if START_IMAGE.startswith("http"):
        await msg.reply_photo(
            photo=START_IMAGE,
            caption=_start_caption(),
            parse_mode="HTML",
            reply_markup=start_keyboard(),
        )
    else:
        await msg.reply_text(_start_caption(), parse_mode="HTML", reply_markup=start_keyboard())

    await send_log_page(context, "sᴛᴀʀᴛ", user)


async def post_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not user or user.id != OWNER_ID:
        return
    channels = get_channels()
    selected = _get_selected(context)
    context.user_data["step"] = "pick_channels"
    await update.effective_message.reply_text(
        "<blockquote>📍 <b>ᴋᴀʜᴀɴ-ᴋᴀʜᴀɴ ʙʜᴇᴊɴᴀ ʜᴀɪ?</b>\nᴄʜᴀɴɴᴇʟs sᴇʟᴇᴄᴛ ᴋᴀʀᴏ:</blockquote>",
        parse_mode="HTML",
        reply_markup=channel_picker_keyboard(channels, selected),
    )


async def addch_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not user or user.id != OWNER_ID:
        return
    context.user_data["step"] = "wait_add_channel"
    await update.effective_message.reply_text(
        "<blockquote>➕ <b>ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ</b>\nꜰᴏʀᴍᴀᴛ: <code>-1001234567890 | Main Channel</code></blockquote>",
        parse_mode="HTML",
    )


async def broadcast_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if not user or user.id != OWNER_ID:
        return
    context.user_data["step"] = "wait_broadcast"
    await update.effective_message.reply_text(
        "<blockquote>📣 <b>ᴘʀɪᴠᴀᴛᴇ ʙʀᴏᴀᴅᴄᴀsᴛ</b>\nᴊᴏ ᴍᴇssᴀɢᴇ/ᴘʜᴏᴛᴏ sᴀʙ ᴘʀɪᴠᴀᴛᴇ ᴜsᴇʀs ᴋᴏ ʙʜᴇᴊɴᴀ ʜᴀɪ ᴡᴏ ʙʜᴇᴊᴏ:</blockquote>",
        parse_mode="HTML",
    )


async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    user = q.from_user if q else None
    if not q or not user:
        return

    data = q.data or ""

    if data == "check_fsub":
        if await is_fsub_ok(update, context):
            await q.answer("Verified!", show_alert=False)
            await start_cmd(update, context)
        else:
            await q.answer("Abhi saare channels join nahi hue!", show_alert=True)
        return

    if data == "noop":
        await q.answer()
        return

    if data == "back_start":
        context.user_data["step"] = None
        await q.message.reply_text(
            _start_caption(),
            parse_mode="HTML",
            reply_markup=start_keyboard(),
        )
        await q.answer()
        return

    if data == "menu_help":
        await q.message.reply_text(
            "<blockquote>"
            "❓ <b>ʜᴇʟᴘ ᴍᴇɴᴜ</b>\n"
            "• <b>ᴘᴏsᴛ ᴄʀᴇᴀᴛᴇ</b> — ᴘᴇʜʟᴇ ᴄʜᴀɴɴᴇʟs ᴄʜᴜɴᴏ, ᴘʜɪʀ ᴍᴇᴅɪᴀ + ᴄᴏʟᴏʀᴇᴅ ʙᴜᴛᴛᴏɴs\n"
            "• <b>ꜰsᴜʙ</b> — ᴊᴏɪɴ ᴄʜᴇᴄᴋ ʙᴇꜰᴏʀᴇ ᴜsɪɴɢ ʙᴏᴛ\n"
            "• <b>ʙʀᴏᴀᴅᴄᴀsᴛ</b> — ᴘʀɪᴠᴀᴛᴇ ᴜsᴇʀs ᴋᴏ ᴍᴇssᴀɢᴇ"
            "</blockquote>",
            parse_mode="HTML",
            reply_markup=start_keyboard(),
        )
        await q.answer()
        return

    if data == "menu_cmds":
        await q.message.reply_text(
            "<blockquote>"
            "⌨️ <b>ᴀʟʟ ᴄᴏᴍᴍᴀɴᴅs</b>\n"
            "• /start — ᴍᴀɪɴ ᴄᴀʀᴅ &amp; ꜰsᴜʙ ᴄʜᴇᴄᴋ\n"
            "• /post — ᴍᴜʟᴛɪ-ᴄʜᴀɴɴᴇʟ ᴘᴏsᴛ ʙᴜɪʟᴅᴇʀ\n"
            "• /addch — ɴᴇᴡ ᴄʜᴀɴɴᴇʟ ᴀᴅᴅ ᴋᴀʀɴᴀ\n"
            "• /broadcast — ᴘʀɪᴠᴀᴛᴇ ᴜsᴇʀ ʙʀᴏᴀᴅᴄᴀsᴛ"
            "</blockquote>",
            parse_mode="HTML",
            reply_markup=commands_keyboard(),
        )
        await q.answer()
        return

    if data == "menu_guide":
        await q.message.reply_text(
            "<blockquote>"
            "📘 <b>ᴄᴏᴍᴘʟᴇᴛᴇ ɢᴜɪᴅᴇ</b>\n"
            "1. <b>ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ</b> sᴇ <code>-100... | Name</code> sᴀᴠᴇ ᴋᴀʀᴏ.\n"
            "2. <b>ᴘᴏsᴛ ᴄʀᴇᴀᴛᴇ</b> ᴅᴀʙᴀᴏ -> ᴛᴀʀɢᴇᴛs sᴇʟᴇᴄᴛ ᴋᴀʀᴏ.\n"
            "3. ᴘʜᴏᴛᴏ/ᴄᴀᴘᴛɪᴏɴ + <code>Label - URL [red|blue|green|pink]</code> ʙʜᴇᴊᴏ.\n"
            "4. ɢʀᴏᴜᴘ ᴍᴇ ʙᴏᴛ ᴀᴅᴅ ᴋᴀʀᴏ -> ʀᴇǫᴜᴇsᴛ/ᴊᴏɪɴ ᴘᴇ ᴅᴍ ᴡᴇʟᴄᴏᴍᴇ ᴊᴀʏᴇɢᴀ."
            "</blockquote>",
            parse_mode="HTML",
            reply_markup=start_keyboard(),
        )
        await q.answer()
        return

    if data.startswith("cmd_"):
        guides = {
            "cmd_start": "🚀 <b>/start</b> — sᴛᴀʀᴛ ᴄᴀʀᴅ, ꜰsᴜʙ ɢᴀᴛᴇ &amp; ʟᴏɢ ᴘᴀɢᴇ.",
            "cmd_post": "📝 <b>/post</b> — ᴄʜᴀɴɴᴇʟ ᴘɪᴄᴋᴇʀ -> sᴇᴛᴛɪɴɢs -> ᴍᴇᴅɪᴀ -> ʙᴜᴛᴛᴏɴs -> sᴇɴᴅ.",
            "cmd_addch": "➕ <b>/addch</b> — ᴄʜᴀɴɴᴇʟ ɪᴅ &amp; ɴᴀᴍᴇ sᴀᴠᴇ ᴋᴀʀɴᴇ ᴋᴇ ʟɪʏᴇ.",
            "cmd_bcast": "📣 <b>/broadcast</b> — sᴀʙ ᴘʀɪᴠᴀᴛᴇ ᴅᴍ ᴜsᴇʀs ᴋᴏ ᴍᴇssᴀɢᴇ.",
        }
        await q.answer(guides.get(data, "Command"), show_alert=True)
        return

    if user.id != OWNER_ID:
        await q.answer("Owner only.", show_alert=True)
        return

    channels = get_channels()
    selected = _get_selected(context)
    opts = _get_opts(context)

    if data == "add_channel":
        context.user_data["step"] = "wait_add_channel"
        await q.message.reply_text(
            "<blockquote>➕ <b>ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ</b>\nꜰᴏʀᴍᴀᴛ: <code>-1001234567890 | Main Channel</code></blockquote>",
            parse_mode="HTML",
        )
        await q.answer()
        return

    if data == "post_create":
        context.user_data["step"] = "pick_channels"
        await q.message.reply_text(
            "<blockquote>📍 <b>ᴋᴀʜᴀɴ-ᴋᴀʜᴀɴ ʙʜᴇᴊɴᴀ ʜᴀɪ?</b>\nᴄʜᴀɴɴᴇʟs sᴇʟᴇᴄᴛ ᴋᴀʀᴏ:</blockquote>",
            parse_mode="HTML",
            reply_markup=channel_picker_keyboard(channels, selected),
        )
        await q.answer()
        return

    if data.startswith("toggle_ch:"):
        cid = data.split(":", 1)[1]
        selected.remove(cid) if cid in selected else selected.add(cid)
        await q.edit_message_reply_markup(reply_markup=channel_picker_keyboard(channels, selected))
        await q.answer()
        return

    if data == "to_settings":
        if not selected:
            await q.answer("Kam se kam 1 channel select karo!", show_alert=True)
            return
        names = ", ".join(channels.get(c, c) for c in selected)
        await q.message.edit_text(
            f"<blockquote>⚙️ <b>ᴘᴏsᴛ sᴇᴛᴛɪɴɢs</b>\nᴛᴀʀɢᴇᴛs: <b>{names}</b></blockquote>",
            parse_mode="HTML",
            reply_markup=settings_keyboard(opts),
        )
        await q.answer()
        return

    if data.startswith("toggle_opt:"):
        key = data.split(":", 1)[1]
        opts[key] = not opts.get(key, False)
        await q.edit_message_reply_markup(reply_markup=settings_keyboard(opts))
        await q.answer()
        return

    if data == "to_media":
        context.user_data["step"] = "wait_media"
        names = ", ".join(channels.get(c, c) for c in selected)
        await q.message.reply_text(
            f"<blockquote>🖼️ <b>ᴀʙ ᴘᴏsᴛ ʙʜᴇᴊᴏ</b>\nᴛᴀʀɢᴇᴛs: <b>{names}</b></blockquote>",
            parse_mode="HTML",
        )
        await q.answer()
        return

    if data == "confirm_send":
        draft = context.user_data.get("draft")
        if not draft or not selected:
            await q.answer("Draft ya channel missing hai.", show_alert=True)
            return

        custom_rows = draft.get("buttons", [])
        markup = (
            InlineKeyboardMarkup([[make_button(b) for b in row] for row in custom_rows])
            if custom_rows
            else None
        )

        for cid in selected:
            chat_id = int(cid)
            if draft.get("photo"):
                await context.bot.send_photo(
                    chat_id=chat_id,
                    photo=draft["photo"],
                    caption=draft.get("caption") or "",
                    parse_mode="HTML",
                    reply_markup=markup,
                    disable_notification=not opts.get("notifications", True),
                    protect_content=opts.get("protected", False),
                )
            else:
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=draft.get("caption") or "",
                    parse_mode="HTML",
                    reply_markup=markup,
                    disable_notification=not opts.get("notifications", True),
                    disable_web_page_preview=not opts.get("link_preview", False),
                    protect_content=opts.get("protected", False),
                )

        context.user_data["step"] = None
        context.user_data["draft"] = None
        await q.message.reply_text(
            "<blockquote>✅ <b>ᴘᴏsᴛ sᴇɴᴛ!</b></blockquote>",
            parse_mode="HTML",
            reply_markup=start_keyboard(),
        )
        await q.answer("Sent!")


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    msg = update.effective_message
    if not user or not msg:
        return

    record_user(user.id)

    if user.id != OWNER_ID:
        return

    step = context.user_data.get("step")

    if step == "wait_add_channel":
        raw = (msg.text or "").strip()
        if "|" not in raw:
            await msg.reply_text("Format: <code>-1001234567890 | Channel Name</code>", parse_mode="HTML")
            return
        cid, title = [x.strip() for x in raw.split("|", 1)]
        add_channel_entry(cid, title)
        context.user_data["step"] = None
        await msg.reply_text(
            f"<blockquote>✅ <b>ᴄʜᴀɴɴᴇʟ ᴀᴅᴅᴇᴅ</b>\n• ɴᴀᴍᴇ: <b>{title}</b>\n• ɪᴅ: <code>{cid}</code></blockquote>",
            parse_mode="HTML",
            reply_markup=start_keyboard(),
        )
        await send_log_page(context, "ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ", user, f"• ᴄʜᴀɴɴᴇʟ: <b>{title}</b> (<code>{cid}</code>)")
        return

    if step == "wait_broadcast":
        users: List[int] = load_state().get("users", [])
        sent = 0
        for uid in users:
            try:
                await context.bot.copy_message(
                    chat_id=uid,
                    from_chat_id=msg.chat_id,
                    message_id=msg.message_id,
                )
                sent += 1
            except TelegramError:
                pass
        context.user_data["step"] = None
        await msg.reply_text(
            f"<blockquote>📣 <b>ʙʀᴏᴀᴅᴄᴀsᴛ ᴅᴏɴᴇ</b>\n• sᴇɴᴛ: <b>{sent}</b> / {len(users)}</blockquote>",
            parse_mode="HTML",
            reply_markup=start_keyboard(),
        )
        return

    if step == "wait_media":
        photo_id = msg.photo[-1].file_id if msg.photo else None
        caption = msg.caption_html if msg.photo else msg.text_html
        context.user_data["draft"] = {"photo": photo_id, "caption": caption or "", "buttons": []}
        context.user_data["step"] = "wait_buttons"
        await msg.reply_text(
            "<blockquote>"
            "🔘 <b>ʙᴜᴛᴛᴏɴs ʙʜᴇᴊᴏ</b> (ʏᴀ <code>skip</code>)\n"
            "<code>Owner - https://t.me/CoderNova [red] &amp;&amp; Updates - https://t.me/NovaBot_Update [blue]</code>"
            "</blockquote>",
            parse_mode="HTML",
        )
        return

    if step == "wait_buttons":
        raw = (msg.text or "").strip()
        draft = context.user_data.get("draft", {})
        draft["buttons"] = [] if raw.lower() == "skip" else parse_buttons(raw)
        context.user_data["draft"] = draft

        channels = get_channels()
        selected = _get_selected(context)
        names = ", ".join(channels.get(c, c) for c in selected)
        await msg.reply_text(
            f"<blockquote>👀 <b>ᴘʀᴇᴠɪᴇᴡ ʀᴇᴀᴅʏ</b>\nᴛᴀʀɢᴇᴛs: <b>{names}</b></blockquote>",
            parse_mode="HTML",
            reply_markup=confirm_keyboard(),
        )


async def on_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    req = update.chat_join_request
    if not req:
        return
    user = req.from_user
    record_user(user.id)
    try:
        await context.bot.send_message(
            chat_id=user.id,
            text=(
                "<blockquote>"
                f"✨ <b>ᴡᴇʟᴄᴏᴍᴇ {user.first_name}!</b>\n"
                f"ᴀᴀᴘᴋɪ ʀᴇǫᴜᴇsᴛ <b>{req.chat.title}</b> ᴍᴇ ᴅᴇᴋʜɪ ɢᴀʏɪ ʜᴀɪ.\n"
                "ɴᴇᴇᴄʜᴇ ʙᴜᴛᴛᴏɴs sᴇ ᴊᴜᴅᴇ ʀᴀʜᴇɪɴ!"
                "</blockquote>"
            ),
            parse_mode="HTML",
            reply_markup=dm_welcome_keyboard(req.chat.title),
        )
    except TelegramError:
        pass


async def on_chat_member_update(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cmu: ChatMemberUpdated = update.chat_member
    if not cmu:
        return
    old_status = cmu.old_chat_member.status
    new_status = cmu.new_chat_member.status
    user = cmu.new_chat_member.user
    if old_status in ("left", "kicked") and new_status in ("member", "restricted"):
        record_user(user.id)
        try:
            await context.bot.send_message(
                chat_id=user.id,
                text=(
                    "<blockquote>"
                    f"🎉 <b>ᴡᴇʟᴄᴏᴍᴇ {user.first_name}!</b>\n"
                    f"<b>{cmu.chat.title}</b> ᴍᴇ ᴊᴏɪɴ ᴋᴀʀɴᴇ ᴋᴇ ʟɪʏᴇ sʜᴜᴋʀɪʏᴀ!"
                    "</blockquote>"
                ),
                parse_mode="HTML",
                reply_markup=dm_welcome_keyboard(cmu.chat.title),
            )
        except TelegramError:
            pass
