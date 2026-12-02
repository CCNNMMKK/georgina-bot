import logging, time, re
from collections import defaultdict
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, filters
import os

TOKEN = os.environ.get("TOKEN")

user_msgs = defaultdict(list)
BAD_WORDS = ["كس", "زربة", "قحبة", "نيج", "خرا", "fuck", "shit"]
LINK_REGEX = r"(https?://|t\.me/|telegram\.me/|www\.|\.com|\.net)"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 انا جورجينا 💙\nحارسة الكروب - امنع الروابط والسب والسبام")

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.chat or msg.chat.type not in ["group", "supergroup"]:
        return
    user = msg.from_user
    text = msg.text or msg.caption or ""
    name = f"@{user.username}" if user.username else user.first_name

    if re.search(LINK_REGEX, text, re.IGNORECASE):
        try:
            await msg.delete()
            await context.bot.send_message(msg.chat.id, f"⚠️ {name} ممنوع الروابط!")
        except: pass
        return

    for w in BAD_WORDS:
        if w in text.lower():
            try:
                await msg.delete()
                await context.bot.send_message(msg.chat.id, f"🤬 {name} ممنوع السب!")
            except: pass
            return

    if msg.forward_from or msg.forward_from_chat:
        try:
            await msg.delete()
            await context.bot.send_message(msg.chat.id, "🚫 ممنوع اعادة التوجيه!")
        except: pass
        return

    now = time.time()
    user_msgs[user.id].append(now)
    user_msgs[user.id] = [t for t in user_msgs[user.id] if now - t < 10]
    if len(user_msgs[user.id]) > 5:
        try:
            await msg.chat.ban_member(user.id)
            await msg.chat.unban_member(user.id)
            await context.bot.send_message(msg.chat.id, f"🔇 {name} انكتم بسبب السبام!")
            user_msgs[user.id].clear()
        except: pass

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL, check))
    print("جورجينا شغالة...")
    app.run_polling()
