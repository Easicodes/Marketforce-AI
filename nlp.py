"""
Natural-Language Processing and Intent Identification Module
--------------------------------------------------------------
Lightweight, dependency-free intent + entity extraction for the
MarketForce chatbot. Uses keyword/regex matching rather than a
heavyweight ML model, which keeps the system usable on low-end
devices and without an internet connection to an AI provider.

Intents supported:
    - price        : "what is the price of maize in Kano?"
    - weather      : "what's the weather like in Jos tomorrow?"
    - help         : "what can you do?"
    - greeting     : "hello"
    - crop_list    : "what crops do you have data for?"
    - unknown      : anything else -> triggers a clarification prompt
"""

import re

KNOWN_CROPS = [
    "maize", "rice", "cassava", "yam", "tomato", "millet",
    "sorghum", "groundnut", "beans", "onion"
]

PRICE_KEYWORDS = ["price", "cost", "how much", "sell for", "selling", "market"]
WEATHER_KEYWORDS = ["weather", "rain", "forecast", "temperature", "climate", "sunny", "storm"]
GREETING_KEYWORDS = ["hello", "hi", "good morning", "good afternoon", "good evening", "hey"]
HELP_KEYWORDS = ["help", "what can you do", "how do i", "how do you work", "commands"]
CROP_LIST_KEYWORDS = ["which crops", "what crops", "list crops", "crops do you have", "what commodities"]


def _find_crop(text: str):
    for crop in KNOWN_CROPS:
        if re.search(rf"\b{crop}s?\b", text):
            return crop
    return None


def _find_location(text: str, known_markets):
    """Very small location extractor: looks for 'in <place>' or a known market name."""
    match = re.search(r"\bin\s+([a-zA-Z\s]+?)(?:[\?\.\!]|$)", text)
    if match:
        candidate = match.group(1).strip().title()
        if candidate:
            return candidate
    for market in known_markets:
        if market.lower() in text:
            return market
    return None


def parse_message(message: str, known_markets):
    """
    Identify the intent of a user's message and extract entities
    (crop, location) needed to fulfil the request.

    Returns a dict: {intent, crop, location, raw}
    """
    text = message.lower().strip()

    crop = _find_crop(text)
    location = _find_location(text, known_markets)

    if any(k in text for k in GREETING_KEYWORDS) and len(text) < 40:
        intent = "greeting"
    elif any(k in text for k in HELP_KEYWORDS):
        intent = "help"
    elif any(k in text for k in CROP_LIST_KEYWORDS):
        intent = "crop_list"
    elif any(k in text for k in WEATHER_KEYWORDS):
        intent = "weather"
    elif crop or any(k in text for k in PRICE_KEYWORDS):
        intent = "price"
    else:
        intent = "unknown"

    return {
        "intent": intent,
        "crop": crop,
        "location": location,
        "raw": message,
    }
