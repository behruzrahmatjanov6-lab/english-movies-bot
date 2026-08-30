import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎬 Search Movies", callback_data="search")],
        [InlineKeyboardButton("🔥 Popular Movies", callback_data="popular")],
    ]

    await update.message.reply_text(
        "🎬 Welcome to English Movies Bot!",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "search":
        context.user_data["searching"] = True
        await query.message.reply_text(
            "🔎 Enter the movie name in English:"
        )

    elif query.data == "popular":
        await query.message.reply_text(
            "🔥 Popular Movies\n\n"
            "1. Inception\n"
            "2. Interstellar\n"
            "3. The Dark Knight\n"
            "4. Avengers: Endgame"
        )


async def movie_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("searching"):
        movie_name = update.message.text

        await update.message.reply_text(
            f"🎬 You searched for: {movie_name}\n\n"
            "Movie information will be added soon."
        )

        context.user_data["searching"] = False


app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, movie_search))

app.run_polling()
