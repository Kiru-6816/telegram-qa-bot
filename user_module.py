from telegram import Update
from telegram.ext import ContextTypes
from config import ADMIN_IDS, anonymous_queries, save_queries
import asyncio

async def start_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 እንኳን በደኅና ወደ SSC ቅድመ ግቢ ጉባኤ የጥያቄዎች መቀበያ ቦት መጡ። ያሉዎትን ማንኛውም አይነት ጥያቄዎች በዚኽ ቦት ይላኩልን። የጥያቄዎትን ምላሽ ማንነትዎ ሳይታወቅ ያገኛሉ። የጥያቄዎትን ምላሽ በትዕግሥት ይጠብቁ።\n\n"
            "\"*በእግዚአብሔር ለተወደዳችሁና ቅዱሳን ልትሆኑ ለተጠራችሁ .. [በዓለም] .. ላላችሁት ሁሉ፥ ከእግዚአብሔር ከአባታችን ከጌታም ከኢየሱስ ክርስቶስ ጸጋና ሰላም ለእናንተ ይሁን።*\" (ሮሜ 1፥7)", parse_mode="Markdown"
        )

async def handle_user_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    query_id = str(update.message.message_id)

    if update.message.text:
        message_text = update.message.text
        anonymous_queries[query_id] = {"user_id": user_id, "answered": False, "type": "text"}

        for admin_id in ADMIN_IDS:
            await context.bot.send_message(chat_id=admin_id, text=f"📩 ጥያቄ (ID: {query_id}): {message_text}")
            await asyncio.sleep(0.5)  # To avoid hitting the rate limit
        
        await update.message.reply_text("✅ ጥያቄዎት ለምላሽ ሰጪዎች ተልኳል። ምላሹን በትዕግሥት ይጠብቁ።")

    elif update.message.voice:
        voice_file_id = update.message.voice.file_id
        anonymous_queries[query_id] = {"user_id": user_id, "answered": False, "type": "voice", "file_id": voice_file_id}

        for admin_id in ADMIN_IDS:
            await context.bot.send_voice(chat_id=admin_id, voice=voice_file_id, caption=f"🎤 የድምጽ ጥያቄ (ID: {query_id})")
            await asyncio.sleep(0.5)  # To avoid hitting the rate limit

        await update.message.reply_text("✅ ጥያቄዎት ለምላሽ ሰጪዎች ተልኳል። ምላሹን በትዕግሥት ይጠብቁ።")

    save_queries()
