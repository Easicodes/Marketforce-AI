"""
Response Generation Module
------------------------------
Turns the structured results from the market and weather modules into
concise, farmer-readable text. Always preserves context (commodity,
market, unit, currency, date for prices; location and period for
weather) and never fabricates a value when a source is unavailable.
"""

import market
import nlp


def greeting():
    return ("Hello! I'm MarketForce \U0001F33E, your farming assistant. "
            "Ask me things like 'price of maize in Kano' or 'weather in Jos this week'.")


def help_text():
    return (
        "I can help you with two things:\n"
        "1. Market prices – e.g. 'how much is rice in Lagos?' or 'maize price'\n"
        "2. Weather – e.g. 'weather in Kaduna' or 'will it rain in Benue?'\n\n"
        "Just ask in plain language and tell me the crop and/or location."
    )


def crop_list_text():
    crops = market.get_known_crops()
    return "I currently have price data for: " + ", ".join(c.title() for c in crops) + "."


def clarify_price(crop=None, location=None):
    if not crop:
        return ("Which crop would you like the price for? " +
                "For example: maize, rice, cassava, yam, tomato, millet, sorghum, groundnut, beans, or onion.")
    markets = market.get_known_markets()
    return (f"Which market should I check for {crop}? "
            f"I have data for: {', '.join(markets)}.")


def price_response(crop, location):
    records = market.lookup_price(crop, location)
    if not records:
        if location:
            # crop exists but not in that market
            all_for_crop = market.lookup_price(crop)
            if all_for_crop:
                markets = ", ".join(r["market"] for r in all_for_crop)
                return (f"I don't have a {crop} price for {location} yet. "
                        f"I do have {crop} prices for: {markets}.")
        return (f"Sorry, I don't have any price records for '{crop}' at the moment. "
                f"Try one of: {', '.join(market.get_known_crops())}.")

    lines = [f"Here's what I have for {crop.title()}:"]
    for r in records:
        lines.append(
            f"• {r['market']}: {r['currency']} {r['price']:,} per {r['unit']} "
            f"(as of {r['date']})"
        )
    lines.append("Note: prices can vary by grade and may have changed since this was last recorded.")
    return "\n".join(lines)


def weather_response(forecast):
    if "error" in forecast:
        return forecast["error"]

    lines = [
        f"Weather for {forecast['location']} (observed {forecast['observed_at']}):",
        f"• Now: {forecast['current_condition']}, {forecast['current_temp_c']}\u00b0C, "
        f"humidity {forecast['humidity_pct']}%, wind {forecast['wind_kmh']} km/h",
        "Outlook:",
    ]
    for day in forecast["forecast"]:
        rain = f", {day['rain_chance_pct']}% rain chance" if day["rain_chance_pct"] is not None else ""
        lines.append(f"  - {day['date']}: {day['condition']}, {day['min_c']}–{day['max_c']}\u00b0C{rain}")
    lines.append("This is a forecast, not a guarantee — plan with some caution around rain-sensitive tasks.")
    return "\n".join(lines)


def clarify_weather():
    return "Which location should I check the weather for? e.g. 'weather in Kano'."


def unknown_response():
    return ("I didn't quite understand that. I can tell you market prices "
            "(e.g. 'price of yam in Nasarawa') or weather (e.g. 'weather in Jos'). "
            "Could you rephrase your question?")
