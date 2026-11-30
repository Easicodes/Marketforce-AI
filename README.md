# MarketForce AI-Chatbot

A working implementation of the chatbot described in the project report
*"MarketForce AI-Chatbot for Smallholder Farmers to Get Real-Time Price
and Weather Information."*

It lets a farmer type a plain-language question and get back:
- **Market prices** for common Nigerian crops (maize, rice, cassava, yam,
  tomato, millet, sorghum, groundnut, beans, onion) across several markets.
- **Live weather** (current conditions + 3-day outlook) for any location,
  via the free, keyless Open-Meteo API.

## How it maps to the report (Chapter 4)

| Report module | File |
|---|---|
| Chatbot Interaction Module | `templates/index.html`, `static/script.js` |
| NLP & Intent Identification Module | `nlp.py` |
| Market Price Information Module | `market.py`, `data/market_prices.json` |
| Weather Information Module | `weather.py` |
| Response Generation Module | `response.py` |
| User/Location/Conversation Management | `app.py` (session handling) |

## Setup

```bash
cd marketforce
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

## Example questions to try

- "price of maize in Kano"
- "how much is rice in Lagos?"
- "weather in Jos"
- "will it rain in Kaduna?"
- "what crops do you have?"
- "help"

## Notes / known limitations (also discussed in the report)

- Market prices come from a local sample dataset (`data/market_prices.json`),
  not a live market-price feed — swap `market.py`'s `_load()` function for a
  real API call to go live.
- Weather uses Open-Meteo, which needs an internet connection and no API key.
- The NLP module is rule/keyword-based rather than a trained ML model — simple,
  fast, and transparent, but it can misread unusual phrasing. Extend
  `nlp.py` if you need more robust entity extraction.
- Conversation history is kept in memory per browser session and is lost on
  server restart. Replace `CHAT_HISTORY` in `app.py` with a real database
  (e.g. SQLite/Postgres) for persistence, as discussed in Section 4.1.4.

## Extending it

- Add more crops/markets: edit `data/market_prices.json`.
- Add local-language support: extend the keyword lists in `nlp.py` and the
  text in `response.py`.
- Add user accounts/auth: build on the `session` scaffolding in `app.py`.
