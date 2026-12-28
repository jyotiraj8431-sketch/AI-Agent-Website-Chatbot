
import os
from flask import Flask, render_template, request, jsonify
import google.generativeai as genai

app = Flask(__name__)

# Gemini API Configuration
API_KEY = os.environ.get("GEMINI_API_KEY")

if API_KEY:
    genai.configure(api_key=API_KEY)

# Gemini Model
model = genai.GenerativeModel("gemini-3.5-flash-lite")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        if not API_KEY:
            return jsonify({
                "reply": "Gemini API Key is missing.",
                "response": "Gemini API Key is missing."
            }), 500

        data = request.get_json(silent=True) or {}
        user_message = data.get("message", "")

        if not user_message:
            return jsonify({
                "reply": "Please enter a message.",
                "response": "Please enter a message."
            }), 400

        prompt = f"""
        You are a helpful AI shopping assistant
        for Tech Store.

        Help customers with:
        - Mobiles
        - Laptops
        - Headphones
        - Computers
        - Electronic gadgets
        - Product recommendations
        - General shopping questions

        Answer in simple and friendly language.

        Customer: {user_message}
        """

        result = model.generate_content(prompt)
        bot_reply = result.text

        return jsonify({
            "reply": bot_reply,
            "response": bot_reply
        })

    except Exception as e:
        print("GEMINI API ERROR:", repr(e))

        return jsonify({
            "reply": "Sorry, something went wrong. Please try again.",
            "response": "Sorry, something went wrong. Please try again."
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )


