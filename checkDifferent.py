#!/usr/bin/env python3

import os

import scraper
from PIL import Image, ImageChops


def load_frame():
    # load() reads the pixels now; otherwise Pillow waits until they are needed,
    # by which time scrape() has overwritten the file
    with Image.open("frame.png") as image:
        image.load()
        return image


def check(currentView):
    """Fetch the latest image. Returns (fetched, changed):
    whether the download worked, and whether the image differs from the previous one."""
    image1 = load_frame() if os.path.exists("frame.png") else None  # The previous image
    if not scraper.scrape(currentView):
        return False, False
    image2 = load_frame()  # The current image on the website

    if image1 is not None and ImageChops.difference(image1, image2).getbbox() is None:
        print("The images are identical.")
        return True, False
    print("The images are different.")
    return True, True
