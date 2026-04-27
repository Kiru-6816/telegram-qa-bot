from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from config import anonymous_queries, ADMIN_IDS, save_queries, pending_admin_replies, pending_voice_reply
import asyncio

async def start_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 ምላሽ ሰጪያችን፥ እንኳን በደኅና ወደ SSC ቅድመ ግቢ ጉባኤ የጥያቄዎች መቀበያ መጡ! ለተጠየቁት ጥያቄዎች ምላሽ ለመስጠት /reply <query_id> <message> ወይም /voice_reply <query_id> (attach voice) ይጠቀሙ።"
    )

async def handle_admin_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text:
        if update.message.text.startswith("/reply"):
            parts = update.message.text.split(" ", 2)
            if len(parts) < 3:
                await update.message.reply_text("⚠️ አጠቃቀም: /reply <query_id> <message>")
                return

            query_id = parts[1]
            reply_message = parts[2]

            if query_id in anonymous_queries:
                answered = anonymous_queries[query_id]["answered"]

                if answered:
                    await update.message.reply_text("⚠️ ይኽ ጥያቄ ከዚኽ በፊት ተመልሷል።")
                    return

                admin_id = update.message.from_user.id            
                await confirm_text_reply(update, context, query_id, reply_message, admin_id)
            else:
                await update.message.reply_text("❌ ተቀባይነት የሌለው የጥያቄ መለያ (Query ID) ነው።")

        elif update.message.text.startswith("/voice_reply"):
            parts = update.message.text.split(" ", 1)
            if len(parts) < 2:
                await update.message.reply_text("⚠️ አጠቃቀም: /voice_reply <query_id>")
                return
            
            query_id = parts[1]

            if query_id in anonymous_queries:
                answered = anonymous_queries[query_id]["answered"]
                if answered:
                    await update.message.reply_text("⚠️ ይኽ ጥያቄ ከዚኽ በፊት ተመልሷል።")
                    return
                
                pending_voice_reply[update.message.from_user.id] = query_id
                await update.message.reply_text(f"✅ አኹን ለጥያቄ ቁጥር {query_id} ምላሽ በድምጽ መስጠት ይችላሉ።")
            else:
                await update.message.reply_text("❌ ተቀባይነት የሌለው የጥያቄ መለያ (Query ID) ነው።")
        else:
            await update.message.reply_text("❌ የማይታወቅ ትዕዛዝ፤ እባክዎን ትክክለኛውን ይጠቀሙ።")
    
    elif update.message.voice:
        admin_id = update.message.from_user.id

        if admin_id in pending_voice_reply:
            query_id = pending_voice_reply[admin_id]
            file_id = update.message.voice.file_id

            await confirm_voice_reply(update, context, query_id, file_id, admin_id)
        else:
            await update.message.reply_text("⚠️ ይኽ የድምጽ ምላሽ ለየትኛው ጥያቄ እንደሆነ አልተገለጸም። በመጀመሪያ /voice_reply <query_id> በመጠቀም ይግለጹ።")

    else:
        await update.message.reply_text("❌ ተቀባይነት የሌለው file format፤ እባክዎን ትክክለኛውን ይጠቀሙ።")

async def confirm_text_reply(update, context, query_id, reply_message, admin_id):
    # Check if the reply_message exceeds the limit
    max_message_length = 4096 - len(f"ይህን ምላሽ ለጠያቂው (QID {query_id}) ለመላክ ይፈልጋሉ?\n\n")
    if len(reply_message) > max_message_length:
        await update.message.reply_text("❌ ስሕተት: ምላሽዎት ከተፈቀደው ከ4096 ቁምፊ አልፏል።")
        return

    # Store pending text reply
    pending_admin_replies[admin_id] = {
        'type': 'text', 'query_id': query_id, 'message': reply_message
    }

    keyboard = [
        [InlineKeyboardButton("✅ አዎ፣ ይላክ", callback_data=f"confirm_text|{query_id}")],
        [InlineKeyboardButton("❌ ይይቅር", callback_data="cancel_reply")]
    ]
    await update.message.reply_text(f"ይህን ምላሽ ለጠያቂው (QID {query_id}) ለመላክ ይፈልጋሉ?\n\n{reply_message}", reply_markup=InlineKeyboardMarkup(keyboard))

async def confirm_voice_reply(update, context, query_id, file_id, admin_id):
    # Store pending voice reply
    pending_admin_replies[admin_id] = {
        'type': 'voice', 'query_id': query_id, 'file_id': file_id
    }
    
    keyboard = [
        [InlineKeyboardButton("✅ አዎ፣ ይላክ", callback_data=f"confirm_voice|{query_id}")],
        [InlineKeyboardButton("❌ ይቅር", callback_data="cancel_reply")]
    ]
    await update.message.reply_text(f"ይህን የድምጽ ምላሽ ለጠያቂው (QID {query_id}) ለመላክ ይፈልጋሉ?", reply_markup=InlineKeyboardMarkup(keyboard))


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data.split('|')
    admin_id = query.from_user.id

    if data[0] == "confirm_text":
        query_id = data[1]
        reply_message = pending_admin_replies[admin_id]["message"]
        target_user_id = anonymous_queries[query_id]["user_id"]

        await context.bot.send_message(chat_id=target_user_id, text=f"📢 የጥያቄዎት ምላሽ:\n\n{reply_message}")

        # Mark as answered and save
        anonymous_queries[query_id]["answered"] = True
        save_queries()

        # Notify all admins
        for admin in ADMIN_IDS:
            await context.bot.send_message(chat_id=admin, text=f"✅ ጥያቄ ቁጥር {query_id} ተመልሷል።")
            await asyncio.sleep(0.5)  # To avoid hitting the rate limit

        await query.edit_message_text(text="✅ ምላሽዎት ለጠያቂው ተልኳል።")
        del pending_admin_replies[admin_id]

    elif data[0] == "confirm_voice":
        query_id = data[1]
        admin_id = query.from_user.id
        file_id = pending_admin_replies[admin_id]["file_id"]
        target_user_id = anonymous_queries[query_id]["user_id"]
        
        await context.bot.send_message(chat_id=target_user_id, text="📢 የጥያቄዎት ምላሽ")
        await context.bot.send_voice(chat_id=target_user_id, voice=file_id)
        
        # Mark as answered and save
        anonymous_queries[query_id]["answered"] = True
        save_queries()

        for admin in ADMIN_IDS:
            await context.bot.send_message(chat_id=admin, text=f"✅ ጥያቄ ቁጥር {query_id} በድምጽ ተመልሷል።")
            await asyncio.sleep(0.5)  # To avoid hitting the rate limit

        await query.edit_message_text(text="✅ ምላሽዎት ለጠያቂው ተልኳል።")
        if admin_id in pending_voice_reply:
            del pending_voice_reply[admin_id]
        if admin_id in pending_admin_replies:
            del pending_admin_replies[admin_id]

    elif data[0] == "cancel_reply":
        await query.edit_message_text(text="❌ ምላሽዎት ተሰርዟል።")
        if admin_id in pending_admin_replies:
            del pending_admin_replies[admin_id]