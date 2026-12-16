#!/usr/bin/env python3

import json
import os
import threading

import RPi.GPIO as GPIO
from PIL import ImageFile

import callableImage
import checkDifferent
import labels
import location
import weather

ImageFile.LOAD_TRUNCATED_IMAGES = True

file_name = "variable.txt"  # Stores the current region (0-8)
settings_name = "settings.json"  # Stores which labels are switched on
interval = 5 * 60  # 5 minutes in seconds

# GPIO pin numbers, from the top button to the bottom one
BUTTON_PINS = [5, 6, 16, 24]

# Set by a button press to wake the main loop early
update_now = threading.Event()


def button_callback(channel):
    # Runs on a separate thread, so it only records what should be shown.
    # The main loop does all the fetching and drawing, so two updates can't overlap.
    print(f"Button pressed on GPIO {channel}")
    if channel == 5:
        currentView = (read_variable_from_file(file_name) + 1) % 9
        write_file(file_name, str(currentView))
        print(f"1st Button: region {currentView}")
        update_now.set()
    elif channel == 6:
        print(f"2nd Button: show state {toggle_setting('showState')}")
        update_now.set()
    elif channel == 16:
        print(f"3rd Button: show weather {toggle_setting('showWeather')}")
        update_now.set()
    elif channel == 24:
        print(f"4th Button: show temperature {toggle_setting('showTemperature')}")
        update_now.set()


def get_labels(settings):
    """Returns (state, weather, temperatures), with None for anything switched off or unknown."""
    state = conditions = temperatures = None
    if settings["showState"] or settings["showWeather"] or settings["showTemperature"]:
        here = location.get_location()
        if here is not None:
            if settings["showState"]:
                state = here[0]
            if settings["showWeather"] or settings["showTemperature"]:
                latest = weather.get_weather(here[1], here[2])
                if latest is not None:
                    if settings["showWeather"]:
                        conditions = latest[0]
                    if settings["showTemperature"]:
                        temperatures = latest[1]
    return state, conditions, temperatures


def checkUpdates():
    """Update the display every 5 minutes, or straight away after a button press."""
    frameView = None  # The region that frame.png shows
    drawn = None  # What is on the display now
    while True:
        update_now.clear()
        currentView = read_variable_from_file(file_name)
        settings = read_settings()
        fetched, changed = checkDifferent.check(currentView)
        if fetched:
            frameView = currentView
        if frameView == currentView:  # Otherwise the new region hasn't downloaded yet
            state, conditions, temperatures = get_labels(settings)
            wanted = (currentView, state, conditions, temperatures)
            if changed or wanted != drawn:
                print(f"Drawing region {currentView}, state: {state}, weather: {conditions}, temperatures: {temperatures}")
                labels.draw("frame.png", "display.png", state, conditions, temperatures)
                callableImage.printImage("display.png")
                drawn = wanted
        update_now.wait(interval)  # Sleeps without using the CPU


def write_file(file_path, text):
    # Write a new file and swap it in, so a half-written one is never read
    with open(file_path + ".new", "w") as file:
        file.write(text)
    os.replace(file_path + ".new", file_path)


def read_variable_from_file(file_path):
    with open(file_path, "r") as file:
        return int(file.read())


def read_settings():
    settings = {"showState": True, "showWeather": True, "showTemperature": True}
    if os.path.exists(settings_name):
        with open(settings_name) as file:
            settings.update(json.load(file))
    return settings


def toggle_setting(name):
    settings = read_settings()
    settings[name] = not settings[name]
    write_file(settings_name, json.dumps(settings))
    return settings[name]


def main():
    GPIO.setmode(GPIO.BCM)  # Use Broadcom pin numbering
    GPIO.setup(BUTTON_PINS, GPIO.IN, pull_up_down=GPIO.PUD_UP)  # Set pins as input with pull-up resistors
    try:
        for pin in BUTTON_PINS:
            GPIO.add_event_detect(pin, GPIO.FALLING, callback=button_callback, bouncetime=300)  # Debounce to avoid multiple detections
        print("Press a button on GPIO pins 5, 6, 16, or 24 (Ctrl+C to exit)")
        checkUpdates()
    except KeyboardInterrupt:
        print("Exiting program...")
    finally:
        GPIO.cleanup()  # Clean up GPIO settings


if __name__ == "__main__":
    main()
