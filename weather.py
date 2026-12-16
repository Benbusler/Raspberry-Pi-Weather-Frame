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
    """Returns an icon name, or None if the weather isn't known."""
    global last
    try:
        response = requests.get("https://api.open-meteo.com/v1/forecast", timeout=15, params={
            "latitude": latitude, "longitude": longitude, "current": "weather_code,is_day"})
        response.raise_for_status()
        current = response.json()["current"]
        last = (describe(current["weather_code"], current["is_day"]), time.monotonic())
        print(f"Weather nearby: {last[0]}")
    except (requests.exceptions.RequestException, ValueError, KeyError, TypeError) as e:
        print(f"Could not get the weather: {e}")
    if last is None or time.monotonic() - last[1] > keep_for:
        return None
    return last[0]
