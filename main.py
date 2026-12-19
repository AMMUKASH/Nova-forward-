import asyncio
from telegram import Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    ChatMemberHandler,
    CommandHandler,
    MessageHandler,
    filters,
)
from config import BOT_TOKEN
from handlers import (
    guide_cmd,
    on_callback,
    on_message,
    on_my_chat_member,
    setreact_cmd,
    start_cmd,
    stat_cmd,
    sync_admin_channels_on_startup,
    syncch_cmd,
)
from server import start_health_server


async def run_bot() -> None:
    runner = await start_health_server()
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("stat", stat_cmd))
    app.add_handler(CommandHandler("stats", stat_cmd))
    app.add_handler(CommandHandler("syncch", syncch_cmd))
    app.add_handler(CommandHandler("guide", guide_cmd))
    app.add_handler(CommandHandler("setreact", setreact_cmd))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(ChatMemberHandler(on_my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))
    app.add_handler(MessageHandler(~filters.COMMAND, on_message))

    await app.initialize()
    await sync_admin_channels_on_startup(app.bot)
    await app.start()
    await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)

    try:
        while True:
            await asyncio.sleep(3600)
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(run_bot())
