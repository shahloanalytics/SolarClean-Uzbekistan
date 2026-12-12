import requests
import pandas as pd

def get_forecast(latitude, longitude, days=7):
    """Fetch daily weather forecast from Open-Meteo; requires internet at runtime."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "precipitation_sum,wind_speed_10m_max,shortwave_radiation_sum",
        "forecast_days": min(max(int(days), 1), 7),
        "timezone": "Asia/Tashkent"
    }
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    payload = response.json()
    daily = payload.get("daily", {})
    return pd.DataFrame({
        "date": daily.get("time", []),
        "precipitation_mm": daily.get("precipitation_sum", []),
        "max_wind_kmh": daily.get("wind_speed_10m_max", []),
        "shortwave_radiation_MJ_m2": daily.get("shortwave_radiation_sum", [])
    })
