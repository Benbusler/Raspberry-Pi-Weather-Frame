#!/usr/bin/env python3

import argparse
import pathlib
import sys

from PIL import Image

from inky.auto import auto




def printImage(photoName):

    inky = auto(ask_user=True, verbose=True)

    image = Image.open(photoName)
    resizedimage = image.resize(inky.resolution)

    try:
        inky.set_image(resizedimage, saturation=1)
    except TypeError:
        inky.set_image(resizedimage)
        print("failed")

    inky.show()

def dummy(photoName):
    print(photoName)
    print(" has been put on the display")
