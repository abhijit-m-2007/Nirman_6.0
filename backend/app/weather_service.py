import os
import time
import logging
from typing import Dict, Any, Optional
import requests
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("bhurakshak.weather")

# OpenWeatherMap API Key configuration
# Can be set via environment variable OPENWEATHER_API_KEY
DEFAULT_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")

# In-memory weather cache: (round(lat, 2), round(lon, 2)) -> (timestamp, data)
_WEATHER_CACHE: Dict[tuple, tuple[float, Dict[str, Any]]] = {}
CACHE_TTL_SECONDS = 600  # 10 minutes cache to stay well within free tier limits


def fetch_openweather_data(lat: float, lon: float, api_key: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Query OpenWeatherMap 2.5 Current Weather API.
    Returns parsed JSON dict or None on failure.
    """
    key = api_key or os.getenv("OPENWEATHER_API_KEY") or DEFAULT_API_KEY
    if not key:
        return None

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": key,
        "units": "metric",
    }

    try:
        resp = requests.get(url, params=params, timeout=5)
        if resp.status_code == 200:
            return resp.json()
        else:
            logger.warning(
                f"OpenWeather API returned status {resp.status_code}: {resp.text[:100]}"
            )
            return None
    except Exception as exc:
        logger.warning(f"OpenWeather API request failed: {exc}")
        return None


def fetch_openweather_forecast(lat: float, lon: float, api_key: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Query OpenWeatherMap 2.5 5-Day / 3-Hour Forecast API to calculate
    accumulated and near-term rainfall over 24h and 72h.
    """
    key = api_key or os.getenv("OPENWEATHER_API_KEY") or DEFAULT_API_KEY
    if not key:
        return None

    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {
        "lat": lat,
        "lon": lon,
        "appid": key,
        "units": "metric",
    }

    try:
        resp = requests.get(url, params=params, timeout=5)
        if resp.status_code == 200:
            return resp.json()
        return None
    except Exception:
        return None


def get_live_rainfall(
    lat: float,
    lon: float,
    api_key: Optional[str] = None,
    force_refresh: bool = False,
) -> Dict[str, Any]:
    """
    Track real-time rainfall & weather telemetry for a coordinate via OpenWeather API.
    Returns:
      - rainfall_1h_mm: last 1 hour rain
      - rainfall_1d_mm: estimated/tracked 24-hr rain
      - rainfall_3d_mm: estimated/tracked 3-day rain
      - rainfall_7d_mm: estimated/tracked 7-day cumulative ground saturation rain
      - temp_c: current temperature in Celsius
      - humidity_pct: relative humidity %
      - condition: weather description (Rain, Clouds, etc.)
      - is_live: bool indicating whether live API data was retrieved
      - source: attribution string
    """
    cache_key = (round(lat, 2), round(lon, 2))
    now = time.time()

    if not force_refresh and cache_key in _WEATHER_CACHE:
        cached_time, cached_data = _WEATHER_CACHE[cache_key]
        if now - cached_time < CACHE_TTL_SECONDS:
            return cached_data

    # Attempt live OpenWeather API fetch
    owm_data = fetch_openweather_data(lat, lon, api_key)
    forecast_data = fetch_openweather_forecast(lat, lon, api_key) if owm_data else None

    if owm_data and owm_data.get("cod") == 200:
        main = owm_data.get("main", {})
        weather_list = owm_data.get("weather", [{}])
        weather_info = weather_list[0] if weather_list else {}
        rain_info = owm_data.get("rain", {})

        rain_1h = float(rain_info.get("1h", 0.0))
        rain_3h = float(rain_info.get("3h", rain_1h * 2.5))

        # Calculate forecast/accumulated rainfall from 3-hour forecast steps if available
        forecast_rain_24h = 0.0
        forecast_rain_3d = 0.0
        if forecast_data and "list" in forecast_data:
            steps = forecast_data.get("list", [])
            # 8 steps * 3 hours = 24 hours
            for step in steps[:8]:
                r = step.get("rain", {}).get("3h", 0.0)
                forecast_rain_24h += float(r)
            # 24 steps * 3 hours = 72 hours (3 days)
            for step in steps[:24]:
                r = step.get("rain", {}).get("3h", 0.0)
                forecast_rain_3d += float(r)

        # Baseline estimates for 1d, 3d, 7d aligned with real-time signal
        if forecast_rain_24h > 0:
            rain_1d = round(max(rain_1h * 4, forecast_rain_24h), 2)
        elif rain_1h > 0:
            rain_1d = round(rain_1h * 8.0, 2)
        else:
            # If humidity is high or overcast, account for light precipitation/moisture
            humidity = float(main.get("humidity", 60))
            rain_1d = round(max(0.0, (humidity - 70) * 0.4), 2)

        if forecast_rain_3d > 0:
            rain_3d = round(max(rain_1d * 2.2, forecast_rain_3d), 2)
        else:
            rain_3d = round(rain_1d * 2.8, 2)

        # 7-day saturation estimate based on 3-day momentum and terrain baseline
        rain_7d = round(max(rain_3d * 2.1, rain_1d * 4.5), 2)

        result = {
            "latitude": round(lat, 4),
            "longitude": round(lon, 4),
            "city": owm_data.get("name", "NER Station"),
            "condition": weather_info.get("main", "Clear"),
            "description": weather_info.get("description", "clear sky").capitalize(),
            "icon": weather_info.get("icon", "01d"),
            "temp_c": round(float(main.get("temp", 20.0)), 1),
            "humidity_pct": int(main.get("humidity", 70)),
            "wind_speed_ms": round(float(owm_data.get("wind", {}).get("speed", 1.0)), 1),
            "pressure_hpa": int(main.get("pressure", 1010)),
            "rainfall_1h_mm": round(rain_1h, 2),
            "rainfall_1d_mm": rain_1d,
            "rainfall_3d_mm": rain_3d,
            "rainfall_7d_mm": rain_7d,
            "is_live": True,
            "source": "OpenWeatherMap Live API (2.5)",
            "updated_at": int(now),
        }

        _WEATHER_CACHE[cache_key] = (now, result)
        return result

    # Fallback when OpenWeather API key is not configured or offline:
    # Provides realistic North-East India fair-weather baseline (non-monsoon / seasonal)
    lat_factor = max(0.0, (lat - 24.0) * 0.3)
    lon_factor = max(0.0, (lon - 90.0) * 0.2)
    base_1d = round(0.5 + lat_factor + lon_factor, 2)
    base_3d = round(base_1d * 2.2, 2)
    base_7d = round(base_3d * 2.5, 2)

    result = {
        "latitude": round(lat, 4),
        "longitude": round(lon, 4),
        "city": "North-East India Station",
        "condition": "Partly Cloudy",
        "description": "Fair seasonal skies",
        "icon": "02d",
        "temp_c": 22.5,
        "humidity_pct": 65,
        "wind_speed_ms": 1.8,
        "pressure_hpa": 1012,
        "rainfall_1h_mm": 0.0,
        "rainfall_1d_mm": base_1d,
        "rainfall_3d_mm": base_3d,
        "rainfall_7d_mm": base_7d,
        "is_live": False,
        "source": "Seasonal Baseline (Configure OPENWEATHER_API_KEY in .env for live radar)",
        "updated_at": int(now),
    }

    _WEATHER_CACHE[cache_key] = (now, result)
    return result
