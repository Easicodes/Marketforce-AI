"""
Weather Information Module
-----------------------------
Retrieves current conditions and a short forecast for a farmer-specified
location using the free, keyless Open-Meteo API:
    - Geocoding:  https://geocoding-api.open-meteo.com/v1/search
    - Forecast:   https://api.open-meteo.com/v1/forecast

No API key is required, which keeps the system affordable to run and
easy to set up, consistent with Chapter 4's design goals. If the
service cannot be reached, the module reports that clearly instead of
inventing a forecast (see response.py).
"""

import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
    95: "Thunderstorm", 96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail",
}


def geocode(location: str):
    """Resolve a place name to latitude/longitude. Returns None on failure."""
    try:
        resp = requests.get(
            GEOCODE_URL,
            params={"name": location, "count": 1, "country": "NG"},
            timeout=6,
        )
        resp.raise_for_status()
        results = resp.json().get("results")
        if not results:
            # retry without restricting to Nigeria, in case of a non-NG location
            resp = requests.get(GEOCODE_URL, params={"name": location, "count": 1}, timeout=6)
            resp.raise_for_status()
            results = resp.json().get("results")
        if not results:
            return None
        top = results[0]
        return {
            "name": top.get("name"),
            "country": top.get("country"),
            "lat": top.get("latitude"),
            "lon": top.get("longitude"),
        }
    except requests.RequestException:
        return None


def get_forecast(location: str):
    """
    Returns a dict with current conditions and a 3-day outlook for the
    given location, or {"error": "..."} if the location or service is
    unavailable.
    """
    place = geocode(location)
    if not place:
        return {"error": f"I couldn't find a location called '{location}'. Could you check the spelling or try a nearby town?"}

    try:
        resp = requests.get(
            FORECAST_URL,
            params={
                "latitude": place["lat"],
                "longitude": place["lon"],
                "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "timezone": "auto",
                "forecast_days": 3,
            },
            timeout=8,
        )
        resp.raise_for_status()
        payload = resp.json()
    except requests.RequestException:
        return {"error": "The weather service could not be reached right now. Please try again shortly."}

    current = payload.get("current", {})
    daily = payload.get("daily", {})

    forecast_days = []
    for i, date in enumerate(daily.get("time", [])):
        forecast_days.append({
            "date": date,
            "condition": WEATHER_CODES.get(daily["weather_code"][i], "Unknown"),
            "max_c": daily["temperature_2m_max"][i],
            "min_c": daily["temperature_2m_min"][i],
            "rain_chance_pct": daily.get("precipitation_probability_max", [None])[i],
        })

    return {
        "location": f"{place['name']}, {place['country']}",
        "observed_at": current.get("time"),
        "current_temp_c": current.get("temperature_2m"),
        "current_condition": WEATHER_CODES.get(current.get("weather_code"), "Unknown"),
        "humidity_pct": current.get("relative_humidity_2m"),
        "wind_kmh": current.get("wind_speed_10m"),
        "forecast": forecast_days,
    }
