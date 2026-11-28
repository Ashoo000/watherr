import time
import requests
from concurrent.futures import ThreadPoolExecutor

from weather import API_KEY
from countries import COUNTRIES

CURRENT_URL = "https://api.weatherapi.com/v1/current.json"
CACHE_SECONDS = 30 * 60
CHUNK_SIZE = 20
_cache = {}  # country -> {"ts": time, "data": dict}


def fetch_one(country, capital):
    hit = _cache.get(country)
    if hit and time.time() - hit["ts"] < CACHE_SECONDS:
        return hit["data"]

    data = {"country": country, "capital": capital, "ok": False}
    try:
        r = requests.get(
            CURRENT_URL,
            params={"key": API_KEY, "q": f"{capital}, {country}", "aqi": "no"},
            timeout=15,
        )
        if r.status_code == 200:
            j = r.json()
            c = j["current"]
            data.update({
                "ok": True,
                "temp_c": c["temp_c"],
                "feels_like_c": c["feelslike_c"],
                "condition": c["condition"]["text"],
                "humidity": c["humidity"],
                "wind_kph": c["wind_kph"],
                "local_time": j["location"]["localtime"],
            })
    except requests.RequestException:
        pass

    if data["ok"]:  # sirf kamyab result cache karo
        _cache[country] = {"ts": time.time(), "data": data}
    return data


def fetch_chunk(start):
    items = COUNTRIES[start:start + CHUNK_SIZE]
    with ThreadPoolExecutor(max_workers=10) as ex:
        return list(ex.map(lambda x: fetch_one(*x), items))


def cached_rows():
    """PDF ke liye: jo mulk abhi cache mein hain unki list (A-Z)."""
    rows = []
    for country, _ in COUNTRIES:
        hit = _cache.get(country)
        if hit:
            rows.append(hit["data"])
    return rows