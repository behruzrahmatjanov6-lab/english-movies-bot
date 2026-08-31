import os
import threading
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# =========================
# SETTINGS
# =========================

BOT_TOKEN = os.getenv("BOT_TOKEN")
OMDB_API_KEY = os.getenv("OMDB_API_KEY")

# =========================
# FLASK API
# =========================

app = Flask(__name__)
CORS(app)


@app.route("/")
def home():
    return "English Movies API + Telegram Bot is running!"


@app.route("/search")
def search():
    title = request.args.get("title", "").strip()

    if not title:
        return jsonify({"error": "Movie title is required"}), 400

    if not OMDB_API_KEY:
        return jsonify({"error": "OMDB_API_KEY is not configured"}), 500

    response = requests.get(
        "https://www.omdbapi.com/",
        params={
            "apikey": OMDB_API_KEY,
            "s": title,
            "type": "movie",
        },
        timeout=10,
    )

    return jsonify(response.json())


# =========================
# TELEGRAM BOT
# =========================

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

        if not OMDB_API_KEY:

            await update.message.reply_text(
                "❌ Movie API is not configured."
            )

            return

        try:

            response = requests.get(
                "https://www.omdbapi.com/",
                params={
                    "apikey": OMDB_API_KEY,
                    "t": movie_name,
                    "type": "movie",
                },
                timeout=10,
            )

            data = response.json()

            if data.get("Response") == "False":

                await update.message.reply_text(
                    "❌ Movie not found."
                )

            else:

                title = data.get("Title", "Unknown")
                year = data.get("Year", "Unknown")
                rating = data.get("imdbRating", "N/A")
                genre = data.get("Genre", "N/A")

                await update.message.reply_text(
                    f"🎬 {title}\n\n"
                    f"📅 Year: {year}\n"
                    f"⭐ IMDb: {rating}\n"
                    f"🎭 Genre: {genre}"
                )

        except Exception:

            await update.message.reply_text(
                "❌ Something went wrong."
            )

        context.user_data["searching"] = False


# =========================
# RUN BOT
# =========================

def run_bot():

    if not BOT_TOKEN:

        print("❌ BOT_TOKEN is not configured.")
        return

    bot_app = Application.builder().token(BOT_TOKEN).build()

    bot_app.add_handler(
        CommandHandler("start", start)
    )

    bot_app.add_handler(
        CallbackQueryHandler(button)
    )

    bot_app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            movie_search,
        )
    )

    print("🤖 Telegram bot is starting...")

    bot_app.run_polling()


# =========================
# START
# =========================

if __name__ == "__main__":

    threading.Thread(
        target=run_bot,
        daemon=True,
    ).start()

    port = int(
        os.environ.get("PORT", 10000)
    )

    app.run(
        host="0.0.0.0",
        port=port,
    )
