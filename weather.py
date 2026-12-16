#!/usr/bin/env python3
"""Gets the current weather near this device from Open-Meteo (free, no account needed)."""

import time

import requests

keep_for = 60 * 60  # If a lookup fails, keep using the last answer for up to an hour
last = None  # (weather, when it was fetched)


def describe(code, is_day):
    """Turn a WMO weather code into the name of one of the icons in icons.py."""
    if code in (0, 1):
        return "sun" if is_day else "moon"
    if code == 2:
        return "partly cloudy day" if is_day else "partly cloudy night"
    if code == 3:
        return "cloudy"
    if code in (45, 48):
        return "fog"
    if 51 <= code <= 67 or 80 <= code <= 82:
        return "rain"
    if 71 <= code <= 77 or code in (85, 86):
        return "snow"
    if 95 <= code <= 99:
        return "storm"
    raise ValueError(f"unknown weather code {code}")


def get_weather(latitude, longitude):
    """Returns (icon name, (temperature, today's high, today's low)) in Fahrenheit,
    or None if the weather isn't known."""
    global last
    try:
        response = requests.get("https://api.open-meteo.com/v1/forecast", timeout=15, params={
            "latitude": latitude, "longitude": longitude, "current": "weather_code,is_day,temperature_2m",
            "daily": "temperature_2m_max,temperature_2m_min", "forecast_days": 1,
            "temperature_unit": "fahrenheit",
            "timezone": "auto"})  # So that "today" is the local day
        response.raise_for_status()
        data = response.json()
        current, today = data["current"], data["daily"]
        temperatures = (round(current["temperature_2m"]),
                        round(today["temperature_2m_max"][0]), round(today["temperature_2m_min"][0]))
        conditions = (describe(current["weather_code"], current["is_day"]), temperatures)
        last = (conditions, time.monotonic())
        print(f"Weather nearby: {conditions}")
    except (requests.exceptions.RequestException, ValueError, KeyError, TypeError, IndexError) as e:
        print(f"Could not get the weather: {e}")
    if last is None or time.monotonic() - last[1] > keep_for:
        return None
    return last[0]
