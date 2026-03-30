"""
clients/weather_api.py — HTTP client para a Open-Meteo API
"""

import urllib.request
import urllib.parse
import json

from rich.console import Console

console = Console()

BASE_URL = "https://api.open-meteo.com/v1/forecast"

BH_LAT = -19.9167
BH_LON = -43.9345

PARAMS_NOW = {
    "latitude":        BH_LAT,
    "longitude":       BH_LON,
    "current":         "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation,weather_code",
    "wind_speed_unit": "kmh",
    "timezone":        "America/Sao_Paulo",
}

PARAMS_FORECAST = {
    "latitude":        BH_LAT,
    "longitude":       BH_LON,
    "daily":           "temperature_2m_max,temperature_2m_min,precipitation_sum,weather_code",
    "wind_speed_unit": "kmh",
    "timezone":        "America/Sao_Paulo",
    "forecast_days":   7,
}

PARAMS_RAIN = {
    "latitude":        BH_LAT,
    "longitude":       BH_LON,
    "hourly":          "precipitation_probability,precipitation",
    "wind_speed_unit": "kmh",
    "timezone":        "America/Sao_Paulo",
    "forecast_days":   1,
}


def fetch(params: dict) -> dict | None:
    """Faz a requisição HTTP e retorna o JSON ou None em caso de erro."""
    url = BASE_URL + "?" + urllib.parse.urlencode(params, doseq=True)
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        console.print(f"\n  [red]erro ao buscar dados: {e}[/red]\n")
        return None


def fetch_now() -> dict | None:
    return fetch(PARAMS_NOW)


def fetch_forecast() -> dict | None:
    return fetch(PARAMS_FORECAST)


def fetch_rain() -> dict | None:
    return fetch(PARAMS_RAIN)