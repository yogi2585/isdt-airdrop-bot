import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from datetime import datetime, timedelta

# In-memory storage (replace with database later)
user_data = {}
TOKEN_REWARD = 10000
LOGIN_REWARD = 250

def get_user(uid):
    if uid not in user_data:
        user_data[uid] = {
            'balance': LOGIN_REWARD,
            'last_login': None,
            'referrals': [],
            'invited_by': None
        }
    return user_data[uid]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    user = get_user(uid)

    if context.args:
        ref = context.args[0]
        if user['invited_by'] is None and ref != str(uid):
            user['invited_by'] = ref
            inviter = get_user(int(ref))
            inviter['balance'] += TOKEN_REWARD
            inviter['referrals'].append(uid)
            await context.bot.send_message(chat_id=int(ref), text=f"🎉 You earned {TOKEN_REWARD} ISDT for referral!")

    await update.message.reply_text(
        f"🎉 Welcome to ISDT Airdrop!\n\n"
        f"💰 Your balance: {user['balance']} ISDT\n"
        f"Use /login daily to claim {LOGIN_REWARD} ISDT.\n"
        f"Share your link: https://t.me/{context.bot.username}?start={uid}"
    )

async def login(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    user = get_user(uid)
    now = datetime.utcnow()
    if user['last_login'] is None or now - user['last_login'] >= timedelta(hours=24):
        user['balance'] += LOGIN_REWARD
        user['last_login'] = now
        await update.message.reply_text(f"✅ Daily reward added! New balance: {user['balance']} ISDT")
    else:
        await update.message.reply_text("⏳ Today’s reward already claimed. Try again tomorrow.")

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_user(update.effective_user.id)
    await update.message.reply_text(f"💼 Balance: {user['balance']} ISDT\n👥 Referrals: {len(user['referrals'])}")

if __name__ == '__main__':
    app = ApplicationBuilder().token(os.getenv("BOT_TOKEN")).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("login", login))
    app.add_handler(CommandHandler("balance", balance))
    print("🔧 ISDT Airdrop Bot running...")
    app.run_polling()