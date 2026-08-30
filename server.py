import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/search")
def search():
    title = request.args.get("title", "").strip()

    if not title:
        return jsonify({"error": "Movie title is required"}), 400

    api_key = os.environ.get("OMDB_API_KEY")

    response = requests.get(
        "https://www.omdbapi.com/",
        params={
            "apikey": api_key,
            "s": title,
            "type": "movie"
        },
        timeout=10
    )

    return jsonify(response.json())


@app.route("/")
def home():
    return "English Movies API is running!"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
