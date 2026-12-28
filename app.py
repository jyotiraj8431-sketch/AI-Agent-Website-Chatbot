
import os
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

API_KEY = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None

BUSINESS_INFO = """
Business Name: TechStore
Products: Smartphones, Laptops, Headphones and Accessories.
Delivery: 3-5 business days.
Return Policy: Eligible unused products can be returned within 7 days.
Payment Methods: UPI, Debit Card and Credit Card.
Customer Support: Monday to Saturday, 10 AM to 6 PM.
"""

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"reply": "Please enter a message."}), 400

    if not client:
        return jsonify({"reply": "AI service is not configured yet."}), 503

    try:
        prompt = f"""
        You are TechStore's helpful customer support chatbot.
        Answer only using the following business information.
        If information is unavailable, say you don't have that information.

        Business Information:
        {BUSINESS_INFO}

        Customer Question: {message}
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return jsonify({"reply": response.text})

    except Exception as e:
        print("GEMINI API ERROR:", repr(e))
        return jsonify({
            "reply": "Sorry, something went wrong. Please try again."
        }), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)

