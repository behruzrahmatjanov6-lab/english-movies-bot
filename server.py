import os
import asyncio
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

BOT_TOKEN = os.getenv("BOT_TOKEN")
OMDB_API_KEY = os.getenv("OMDB_API_KEY")

app = Flask(__name__)
CORS(app)


# =========================
# WEB / MINI APP API
# =========================

@app.route("/")
def home():
    return "English Movies Bot is running!"


@app.route("/search")
def search():
    title = request.args.get("title", "").strip()

    if not title:
        return jsonify({
            "Response": "False",
            "Error": "Movie title is required"
        })

    if not OMDB_API_KEY:
        return jsonify({
            "Response": "False",
            "Error": "OMDB_API_KEY is missing"
        }), 500

    try:
        response = requests.get(
            "https://www.omdbapi.com/",
            params={
                "apikey": OMDB_API_KEY,
                "s": title,
                "type": "movie"
            },
            timeout=10
        )

        return jsonify(response.json())

    except Exception as e:
        return jsonify({
            "Response": "False",
            "Error": "API request failed"
        }), 500


# =========================
# TELEGRAM BOT
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [
            InlineKeyboardButton(
                "🎬 Search Movies",
                callback_data="search"
            )
        ],
        [
            InlineKeyboardButton(
                "🔥 Popular Movies",
                callback_data="popular"
            )
        ]
    ]

    await update.message.reply_text(
        "🎬 Welcome to English Movies Bot!",
        reply_markup=InlineKeyboardMarkup(keyboard)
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

    if not context.user_data.get("searching"):
        return

    movie_name = update.message.text.strip()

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
                "type": "movie"
            },
            timeout=10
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
            plot = data.get("Plot", "No description available.")
            poster = data.get("Poster")

            message = (
                f"🎬 {title}\n\n"
                f"📅 Year: {year}\n"
                f"⭐ IMDb: {rating}\n"
                f"🎭 Genre: {genre}\n\n"
                f"📖 {plot}"
            )

            if poster and poster != "N/A":

                await update.message.reply_photo(
                    photo=poster,
                    caption=message
                )

            else:

                await update.message.reply_text(message)

    except Exception as e:

        print("Movie search error:", e)

        await update.message.reply_text(
            "❌ Something went wrong while searching."
        )

    context.user_data["searching"] = False


# =========================
# TELEGRAM BOT START
# =========================

async def start_bot():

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
            movie_search
        )
    )

    print("🤖 Telegram bot is starting...")

    await bot_app.initialize()
    await bot_app.start()
    await bot_app.updater.start_polling()

    await asyncio.Event().wait()


def run_bot():

    asyncio.run(start_bot())


# =========================
# MAIN
# =========================

if __name__ == "__main__":

    bot_thread = threading.Thread(
        target=run_bot,
        daemon=True
    )

    bot_thread.start()

    port = int(
        os.environ.get("PORT", 10000)
    )

    app.run(
        host="0.0.0.0",
        port=port
    )
