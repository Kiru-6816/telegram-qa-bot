from telegram import Update
from telegram.ext import CallbackContext
from config import ADMIN_IDS
from user_module import handle_user_message, start_user
from admin_module import handle_admin_message, start_admin

async def start(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id in ADMIN_IDS:
        await start_admin(update, context)
    else:
        await start_user(update, context)

async def message_router(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id in ADMIN_IDS:
        await handle_admin_message(update, context)
    else:
        await handle_user_message(update, context)
