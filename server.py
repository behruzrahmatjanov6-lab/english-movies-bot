import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route("/search")
def search():
    title = request.args.get("title", "").strip()

    if not title:
        return jsonify({"error": "Movie title is required"}), 400

    api_key = os.environ.get("OMDB_API_KEY")

    if not api_key:
        return jsonify({"error": "OMDB_API_KEY is not configured"}), 500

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
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
