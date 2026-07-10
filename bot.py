import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# ====== التوكن الخاص بك من @BotFather ======
TOKEN = "8805005582:AAG5_NSlPRvK0CeLohA273X6n-0Q4H3MiYQ"

# ====== معرفك الشخصي (Admin ID) من @userinfobot ======
ADMIN_ID = 6434129796

# ====== قاعدة بيانات مؤقتة (في الذاكرة) ======
user_data = {}  # {user_id: {"referrals": 0, "referral_code": "xyz"}}
referral_codes = {}  # {"code": user_id}

# ====== دالة توليد رابط دعوة فريد ======
import random
import string

def generate_referral_code(user_id):
    code = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    referral_codes[code] = user_id
    return code

# ====== أمر /start ======
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id

    if user_id not in user_data:
        code = generate_referral_code(user_id)
        user_data[user_id] = {"referrals": 0, "referral_code": code}

    welcome_text = f"""
🌟 مرحباً بك في بوت القمة الرقمية!

🎯 استخدم الأوامر التالية:
/referral - للحصول على رابط دعوتك الخاص
/top - لعرض ترتيب الدعوات
/stats - لإحصائياتك

💡 كل 5 دعوات = محتوى حصري!
    """
    await update.message.reply_text(welcome_text)

# ====== أمر /referral ======
async def referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_data:
        await update.message.reply_text("⚠️ استخدم /start أولاً.")
        return

    code = user_data[user_id]["referral_code"]
    bot_username = (await context.bot.get_me()).username
    link = f"https://t.me/{bot_username}?start=ref_{code}"

    text = f"""
🔗 رابط دعوتك الخاص:
{link}

👥 شارك هذا الرابط مع أصدقائك!
كل من ينضم عبر رابطك يُحتسب كدعوة لك.
    """
    await update.message.reply_text(text)

# ====== أمر /top ======
async def top(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not user_data:
        await update.message.reply_text("📊 لا توجد بيانات بعد.")
        return

    sorted_users = sorted(user_data.items(), key=lambda x: x[1]["referrals"], reverse=True)
    top_text = "🏆 ترتيب المتصدرين:\n\n"
    for i, (user_id, data) in enumerate(sorted_users[:10], 1):
        try:
            user = await context.bot.get_chat(user_id)
            name = user.first_name or "مجهول"
        except:
            name = "مجهول"
        top_text += f"{i}. {name} — {data['referrals']} دعوة\n"

    await update.message.reply_text(top_text)

# ====== أمر /stats ======
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_data:
        await update.message.reply_text("⚠️ استخدم /start أولاً.")
        return

    data = user_data[user_id]
    text = f"""
📊 إحصائياتك:
👤 اسمك: {update.effective_user.first_name}
📥 عدد الدعوات: {data['referrals']}
🔗 رابط دعوتك: /referral
    """
    await update.message.reply_text(text)

# ====== التعامل مع روابط الدعوة ======
async def handle_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    args = context.args

    if user_id not in user_data:
        code = generate_referral_code(user_id)
        user_data[user_id] = {"referrals": 0, "referral_code": code}

    if args and args[0].startswith("ref_"):
        ref_code = args[0][4:]
        if ref_code in referral_codes:
            referrer_id = referral_codes[ref_code]
            if referrer_id != user_id:
                user_data[referrer_id]["referrals"] += 1
                await update.message.reply_text(f"✅ تم تسجيل دخولك عبر دعوة! ({user_data[referrer_id]['referrals']})")

    await start(update, context)

# ====== تشغيل البوت ======
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", handle_start))
    app.add_handler(CommandHandler("referral", referral))
    app.add_handler(CommandHandler("top", top))
    app.add_handler(CommandHandler("stats", stats))

    print("✅ البوت يعمل...")
    app.run_polling()

if __name__ == "__main__":
    main()