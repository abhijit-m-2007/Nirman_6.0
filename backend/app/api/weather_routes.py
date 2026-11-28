import os
from typing import Optional
from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel

from app.weather_service import get_live_rainfall, DEFAULT_API_KEY

router = APIRouter(
    prefix="/weather",
    tags=["weather"]
)


class WeatherConfigPayload(BaseModel):
    api_key: str


@router.get("/live")
def get_live_weather(
    lat: float = Query(..., description="Latitude coordinate"),
    lon: float = Query(..., description="Longitude coordinate"),
    api_key: Optional[str] = Query(None, description="Optional OpenWeather API Key override"),
    refresh: bool = Query(False, description="Force bypass 10-minute cache"),
):
    """
    Fetch real-time weather and rainfall tracking metrics from OpenWeatherMap API.
    """
    try:
        data = get_live_rainfall(lat=lat, lon=lon, api_key=api_key, force_refresh=refresh)
        return data
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve weather data: {exc}"
        )


@router.get("/rainfall")
def get_rainfall_tracking(
    lat: float = Query(..., description="Latitude coordinate"),
    lon: float = Query(..., description="Longitude coordinate"),
):
    """
    Specialized rainfall tracking endpoint returning 1h, 24h (1-day), 3-day, and 7-day
    rainfall accumulation values derived from OpenWeatherMap for landslide triggers.
    """
    weather = get_live_rainfall(lat=lat, lon=lon)
    return {
        "latitude": weather["latitude"],
        "longitude": weather["longitude"],
        "location": weather["city"],
        "rainfall_tracking": {
            "rate_1h_mm": weather["rainfall_1h_mm"],
            "cumulative_1d_mm": weather["rainfall_1d_mm"],
            "cumulative_3d_mm": weather["rainfall_3d_mm"],
            "cumulative_7d_mm": weather["rainfall_7d_mm"],
        },
        "condition": weather["condition"],
        "description": weather["description"],
        "humidity_pct": weather["humidity_pct"],
        "is_live": weather["is_live"],
        "source": weather["source"],
    }


@router.post("/config")
def update_weather_api_key(payload: WeatherConfigPayload):
    """
    Dynamically configure or update the OpenWeatherMap API key at runtime.
    """
    os.environ["OPENWEATHER_API_KEY"] = payload.api_key.strip()
    return {
        "status": "success",
        "message": "OpenWeather API key updated for current session",
        "key_preview": f"{payload.api_key[:4]}...{payload.api_key[-4:]}" if len(payload.api_key) >= 8 else "configured"
    }
