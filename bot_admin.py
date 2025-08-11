from telegram import Update, InputFile, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "7549071691:AAErf-ruTwaAQMPdZn8v-5FXlQWK4b8Eoeg"
KATA_TERLARANG = ["spam", "iklan", "link jelek"]
PERINGATAN = {}
ADMIN_CHAT_ID = 1853790727
ADMIN_USERNAME = "prwnto"  # Ganti dengan username admin (tanpa @)
BANNER_PATH = "genx2.png"  # Ganti dengan file lokal atau URL gambar

# /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Halo! Aku bot admin grup 🚀")

# Filter pesan
async def filter_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    username = update.message.from_user.username or update.message.from_user.full_name
    text = update.message.text.lower()

    if any(kata in text for kata in KATA_TERLARANG):
        await update.message.delete()
        PERINGATAN[user_id] = PERINGATAN.get(user_id, 0) + 1
        warning_count = PERINGATAN[user_id]

        await update.message.reply_text(f"⚠️ @{username}, ini peringatan {warning_count}/3.")

        if warning_count >= 3:
            await context.bot.ban_chat_member(update.effective_chat.id, user_id)
            await update.effective_chat.send_message(f"🚫 @{username} telah di-*kick* dari grup.")
            await context.bot.send_message(
                chat_id=ADMIN_CHAT_ID,
                text=f"User @{username} diblokir karena spam."
            )

# /reset command
async def reset_warning(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id == ADMIN_CHAT_ID:
        PERINGATAN.clear()
        await update.message.reply_text("✅ Semua peringatan sudah direset.")
    else:
        await update.message.reply_text("❌ Kamu tidak punya akses.")

# Welcome message dengan banner + tombol hubungi admin
async def welcome_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        nama = member.first_name
        username = f"@{member.username}" if member.username else nama
        caption = (
            f"👋 Selamat datang {username} di grup {update.effective_chat.title}!\n"
            f"Semoga betah di sini 🚀\n\n"
            f"Jika ada pertanyaan, silakan hubungi admin."
        )

        # Tombol Hubungi Admin
        keyboard = [
            [InlineKeyboardButton("📩 Hubungi Admin", url=f"https://t.me/{ADMIN_USERNAME}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        try:
            await update.message.reply_photo(
                photo=InputFile(BANNER_PATH),
                caption=caption,
                reply_markup=reply_markup
            )
        except:
            await update.message.reply_text(caption, reply_markup=reply_markup)

# Jalankan bot
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("reset", reset_warning))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, filter_message))
app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_member))
app.run_polling()