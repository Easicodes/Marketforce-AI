"""
MarketForce AI-Chatbot
===========================
A working implementation of the system described in the accompanying
project report: a conversational chatbot that gives smallholder
farmers market-price and weather information.

Modules (mapped to Chapter 4 of the report):
    nlp.py       -> Natural-Language Processing & Intent Identification Module
    market.py    -> Market Price Information Module
    weather.py   -> Weather Information Module
    response.py  -> Response Generation Module
    app.py       -> Chatbot Interaction Module + User/Location/Session Management

Run:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000 in a browser.
"""

from flask import Flask, render_template, request, jsonify, session
import uuid

import nlp
import market
import weather
import response

app = Flask(__name__)
app.secret_key = "marketforce-dev-secret-change-me"

# In-memory chat history per session (User/Location/Conversation Management Module).
# For a production deployment this would be a database table, as described in
# Section 4.1.6 of the report.
CHAT_HISTORY = {}


def get_session_id():
    if "sid" not in session:
        session["sid"] = str(uuid.uuid4())
    return session["sid"]


@app.route("/")
def index():
    sid = get_session_id()
    CHAT_HISTORY.setdefault(sid, [])
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    sid = get_session_id()
    history = CHAT_HISTORY.setdefault(sid, [])

    user_message = (request.json or {}).get("message", "").strip()
    if not user_message:
        return jsonify({"reply": "Please type a question — for example, 'price of maize in Kano'."})

    known_markets = market.get_known_markets()
    parsed = nlp.parse_message(user_message, known_markets)

    # Remember the last location the farmer mentioned, so they don't have
    # to repeat it on every message (see Section 4.1.2, Module F).
    if parsed["location"]:
        session["last_location"] = parsed["location"]
    elif "last_location" in session and parsed["intent"] == "weather":
        parsed["location"] = session["last_location"]

    intent = parsed["intent"]

    if intent == "greeting":
        reply = response.greeting()
    elif intent == "help":
        reply = response.help_text()
    elif intent == "crop_list":
        reply = response.crop_list_text()
    elif intent == "price":
        if not parsed["crop"]:
            reply = response.clarify_price(parsed["crop"], parsed["location"])
        else:
            reply = response.price_response(parsed["crop"], parsed["location"])
    elif intent == "weather":
        if not parsed["location"]:
            reply = response.clarify_weather()
        else:
            forecast = weather.get_forecast(parsed["location"])
            reply = response.weather_response(forecast)
    else:
        reply = response.unknown_response()

    history.append({"role": "user", "text": user_message})
    history.append({"role": "bot", "text": reply})

    return jsonify({"reply": reply, "intent": intent})


@app.route("/api/history")
def get_history():
    sid = get_session_id()
    return jsonify(CHAT_HISTORY.get(sid, []))


@app.route("/api/crops")
def api_crops():
    return jsonify(market.get_known_crops())


@app.route("/api/markets")
def api_markets():
    return jsonify(market.get_known_markets())


if __name__ == "__main__":
    app.run(debug=True)
