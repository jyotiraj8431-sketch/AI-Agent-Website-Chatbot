
import os
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

API_KEY = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        if not client:
            return jsonify({
                "reply": "Gemini API Key is missing."
            }), 500

        data = request.get_json(silent=True) or {}
        message = data.get("message", "").strip()

        if not message:
            return jsonify({
                "reply": "Please enter a message."
            }), 400

        prompt = f"""
        You are a friendly AI shopping assistant
        for TechStore.

        Help customers with:
        - Mobiles
        - Laptops
        - Headphones
        - Computers
        - Electronic gadgets
        - Product recommendations

        Answer in simple and friendly language.

        Customer: {message}
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return jsonify({
            "reply": response.text or "Please try again."
        })

    except Exception as e:
        print("GEMINI ERROR:", repr(e))
        return jsonify({
            "reply": "Sorry, something went wrong. Please try again."
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )

