#!/usr/bin/env python3
"""Finds roughly where this device is, from its public IP address."""

import requests

found = None  # Remembered after the first successful lookup


def get_location():
    """Returns (state, latitude, longitude), or None if the lookup fails."""
    global found
    if found is None:
        try:
            response = requests.get("https://ipinfo.io/json", timeout=15)
            response.raise_for_status()
            data = response.json()
            latitude, longitude = data["loc"].split(",")
            # One decimal place is about 10 km: plenty for weather, without sharing more than needed
            found = (data["region"], round(float(latitude), 1), round(float(longitude), 1))
            print(f"This device is in {found[0]}")
        except (requests.exceptions.RequestException, ValueError, KeyError) as e:
            print(f"Could not look up the location: {e}")
    return found
