import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("WEATHER_API_KEY")
BASE_URL = "https://api.weatherapi.com/v1/forecast.json"

# Company -> headquarter city (with country)
COMPANIES = {
    "google": "Mountain View, USA", "apple": "Cupertino, USA",
    "microsoft": "Redmond, USA", "amazon": "Seattle, USA",
    "meta": "Menlo Park, USA", "facebook": "Menlo Park, USA",
    "tesla": "Austin, USA", "netflix": "Los Gatos, USA",
    "nvidia": "Santa Clara, USA", "openai": "San Francisco, USA",
    "anthropic": "San Francisco, USA", "samsung": "Seoul, South Korea",
    "sony": "Tokyo, Japan", "toyota": "Toyota City, Japan",
    "alibaba": "Hangzhou, China", "huawei": "Shenzhen, China",
    "tencent": "Shenzhen, China", "systems limited": "Lahore, Pakistan",
    "netsol": "Lahore, Pakistan", "engro": "Karachi, Pakistan",
    "hbl": "Karachi, Pakistan", "jazz": "Islamabad, Pakistan",
    "ptcl": "Islamabad, Pakistan",
}

# Big cities with the correct country (a name can exist in many places)
PREFERRED = {
    "karachi": "Karachi, Pakistan", "lahore": "Lahore, Pakistan",
    "islamabad": "Islamabad, Pakistan", "rawalpindi": "Rawalpindi, Pakistan",
    "faisalabad": "Faisalabad, Pakistan", "peshawar": "Peshawar, Pakistan",
    "quetta": "Quetta, Pakistan", "multan": "Multan, Pakistan",
    "london": "London, United Kingdom", "paris": "Paris, France",
    "dubai": "Dubai, United Arab Emirates", "delhi": "Delhi, India",
    "mumbai": "Mumbai, India", "new york": "New York, USA",
    "tokyo": "Tokyo, Japan", "beijing": "Beijing, China",
    "istanbul": "Istanbul, Turkey", "riyadh": "Riyadh, Saudi Arabia",
}

# Filler words removed from full sentences
STOP_WORDS = {
    "what", "whats", "what's", "is", "the", "temperature", "temprature",
    "temp", "weather", "in", "of", "at", "for", "today", "now", "tell",
    "me", "about", "how", "hows", "how's", "current", "forecast", "please",
    "show", "check", "city", "a", "tomorrow", "like", "its", "it's",
}


def extract_place(text):
    """'what is the temprature in karachi today' -> 'karachi'"""
    text = text.strip()
    if "," in text:  # user already typed 'Karachi, Pakistan'
        return text
    words = re.findall(r"[A-Za-z'\-]+", text)
    kept = [w for w in words if w.lower() not in STOP_WORDS]
    return " ".join(kept) if kept else text


def resolve_location(text):
    place = extract_place(text)
    key = place.lower()
    return COMPANIES.get(key) or PREFERRED.get(key) or place


def make_description(w):
    today = w["forecast"][0]
    return (
        f"Right now in {w['city']}, {w['country']} it is {w['temp_c']}\u00b0C "
        f"with {w['condition'].lower()} (feels like {w['feels_like_c']}\u00b0C). "
        f"Humidity is {w['humidity']}% and wind is blowing at {w['wind_kph']} km/h "
        f"from the {w['wind_dir']}. "
        f"Today's high is {today['max_c']}\u00b0C and low is {today['min_c']}\u00b0C, "
        f"with a {today['rain_chance']}% chance of rain. "
        f"Sunrise is at {w['sunrise']} and sunset at {w['sunset']}."
    )


def get_weather(user_text):
    if not API_KEY:
        raise ValueError("WEATHER_API_KEY was not found in the .env file.")

    location = resolve_location(user_text)

    response = requests.get(
        BASE_URL,
        params={"key": API_KEY, "q": location, "days": 3, "aqi": "no", "alerts": "no"},
        timeout=15,
    )

    if response.status_code != 200:
        message = response.json().get("error", {}).get("message", "Unknown error")
        raise ValueError(f"Weather not found: {message}")

    data = response.json()
    current = data["current"]
    astro = data["forecast"]["forecastday"][0]["astro"]

    forecast = []
    for day in data["forecast"]["forecastday"]:
        forecast.append({
            "date": day["date"],
            "max_c": day["day"]["maxtemp_c"],
            "min_c": day["day"]["mintemp_c"],
            "condition": day["day"]["condition"]["text"],
            "icon": "https:" + day["day"]["condition"]["icon"],
            "rain_chance": day["day"]["daily_chance_of_rain"],
        })

    weather = {
        "searched_for": user_text.strip(),
        "city": data["location"]["name"],
        "region": data["location"]["region"],
        "country": data["location"]["country"],
        "local_time": data["location"]["localtime"],
        "temp_c": current["temp_c"],
        "feels_like_c": current["feelslike_c"],
        "condition": current["condition"]["text"],
        "icon": "https:" + current["condition"]["icon"],
        "humidity": current["humidity"],
        "wind_kph": current["wind_kph"],
        "wind_dir": current["wind_dir"],
        "pressure_mb": current["pressure_mb"],
        "vis_km": current["vis_km"],
        "uv": current["uv"],
        "cloud": current["cloud"],
        "sunrise": astro["sunrise"],
        "sunset": astro["sunset"],
        "forecast": forecast,
    }
    weather["description"] = make_description(weather)
    return weather