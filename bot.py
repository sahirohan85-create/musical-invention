import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes

BOT_TOKEN = "7662849565:AAH1STVHXOnLDxrMg-7HMNZVzrn--SDLLzE"

# 👑 Admin IDs
ADMINS = [5985701716, -1003646837752, -1003841032340]

# 💾 Data
users = set()
blocked = set()
active_chat = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    users.add(user_id)
    await update.message.reply_text("👋 Welcome! Admin will reply soon.")

async def user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMINS:
        return

    try:
        target = int(context.args[0])
        active_chat[update.effective_user.id] = target
        await update.message.reply_text(f"✅ Now chatting with {target}")
    except:
        await update.message.reply_text("❌ Use: /user 123456")

async def delete_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMINS:
        return

    try:
        uid = int(context.args[0])
        blocked.add(uid)
        await update.message.reply_text(f"❌ User {uid} blocked")
    except:
        await update.message.reply_text("❌ Use: /delete 123456")

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMINS:
        return

    msg = " ".join(context.args)
    for u in users:
        try:
            await context.bot.send_message(chat_id=u, text=msg)
        except:
            pass

    await update.message.reply_text("✅ Broadcast sent")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    msg = update.message

    # save user
    users.add(user_id)

    # ❌ blocked user
    if user_id in blocked:
        return

    # ================= ADMIN =================
    if user_id in ADMINS:

        # chatting with selected user
        if user_id in active_chat:
            target = active_chat[user_id]

            if msg.text:
                await context.bot.send_message(chat_id=target, text=msg.text)
            else:
                await msg.forward(chat_id=target)

            return

    # ================= USER =================
    await msg.reply_text("👋 Message received")

    # forward to admins
    for admin in ADMINS:
        await msg.forward(chat_id=admin)

# 🚀 Run bot
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("user", user_command))
app.add_handler(CommandHandler("delete", delete_command))
app.add_handler(CommandHandler("broadcast", broadcast))
app.add_handler(MessageHandler(filters.ALL, handle_message))

print("Bot running...")
app.run_polling()