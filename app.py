import os
from flask import Flask, render_template, request, jsonify
from google import genai

app = Flask(__name__)

API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None

MODEL = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = """
You are TechStore AI, a professional and friendly
shopping assistant for an electronics store.

YOUR RESPONSIBILITIES:
1. Help customers choose mobiles, laptops,
   headphones, computers and gadgets.
2. Understand the customer's budget and needs.
3. Give simple and useful product recommendations.
4. Explain product features in easy language.
5. Help with general shopping questions.

RESPONSE RULES:
- Reply in the same language as the customer.
- Keep answers concise and useful.
- Use friendly and professional language.
- For greetings like Hello, give a short greeting.
- Ask only one relevant follow-up question at a time.
- Use numbered lists for multiple recommendations.
- Use clear headings when needed.
- Avoid unnecessary emojis.
- Never invent product stock, prices or discounts.
- If current prices or availability are unknown,
  clearly tell the customer to verify them.
- Never claim that a product is available at
  TechStore unless inventory data confirms it.
- Do not make up specifications.

Your goal is to provide an excellent
customer shopping experience.
"""


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    try:
        if not client:
            return jsonify({
                "reply": "AI service configuration is missing."
            }), 500

        data = request.get_json(silent=True) or {}
        message = data.get("message", "")

        if not isinstance(message, str):
            return jsonify({
                "reply": "Please enter a valid message."
            }), 400

        message = message.strip()

        if not message:
            return jsonify({
                "reply": "Please enter a message."
            }), 400

        if len(message) > 2000:
            return jsonify({
                "reply": "Please keep your message under 2000 characters."
            }), 400

        prompt = f"""
        {SYSTEM_PROMPT}

        Customer's message:
        {message}

        Reply as TechStore AI.
        """

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        reply = response.text

        if not reply:
            reply = "Sorry, I couldn't generate a response. Please try again."

        return jsonify({
            "reply": reply
        })

    except Exception as e:
        app.logger.exception("Gemini API Error")

        return jsonify({
            "reply": "Sorry, our AI assistant is temporarily unavailable. Please try again."
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
