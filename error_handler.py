import logging
from telegram import Update
from telegram.ext import ContextTypes

# Setup logger
logger = logging.getLogger(__name__)

# Replace with your main admin’s Telegram user ID if you want error notifications
MAIN_ADMIN_ID = 1447245564  

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error(msg="Exception while handling an update:", exc_info=context.error)

    # Notify admin (optional)
    if MAIN_ADMIN_ID:
        try:
            await context.bot.send_message(
                chat_id=MAIN_ADMIN_ID,
                text=f"⚠️ An error occurred:\n{context.error}"
            )
        except Exception as e:
            logger.error(f"Failed to notify admin: {e}")

    # Optionally, reply to user if applicable
    if update and hasattr(update, "message") and update.message:
        try:
            await update.message.reply_text("⚠️ Oops! Something went wrong. The developer has been notified.")
        except Exception as e:
            logger.error(f"Failed to notify user: {e}")
