#!/usr/bin/env python3
"""Draws simple weather icons, using colours the e-ink display can show."""

import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SIZE = 240  # Icons are drawn at this size, then shrunk so their edges are smooth

WHITE, YELLOW, BLUE = (255, 255, 255), (255, 255, 0), (0, 0, 255)


def new_mask():
    mask = Image.new("L", (SIZE, SIZE), 0)
    return mask, ImageDraw.Draw(mask)


def circle(pen, x, y, r, fill=255):
    pen.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def add(icon, mask, colour):
    """Add a shape to the icon, with a black outline around it."""
    outline = mask.filter(ImageFilter.MaxFilter(13))
    icon.paste((0, 0, 0, 255), mask=outline)
    icon.paste(colour + (255,), mask=mask)


def add_sun(icon, x, y, r):
    mask, pen = new_mask()
    circle(pen, x, y, r)
    for i in range(8):
        dx, dy = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
        pen.line((x + dx * r * 1.4, y + dy * r * 1.4, x + dx * r * 1.85, y + dy * r * 1.85), fill=255, width=12)
    add(icon, mask, YELLOW)


def add_moon(icon, x, y, r):
    mask, pen = new_mask()
    circle(pen, x, y, r)
    circle(pen, x + r * 0.5, y - r * 0.3, r * 0.85, fill=0)
    add(icon, mask, YELLOW)


def add_cloud(icon, x, y, w):
    """x, y is the top left corner; the cloud is about 0.65 as tall as it is wide."""
    mask, pen = new_mask()
    for cx, cy, r in ((0.21, 0.43, 0.21), (0.47, 0.29, 0.29), (0.78, 0.42, 0.22)):
        circle(pen, x + cx * w, y + cy * w, r * w)
    pen.rectangle((x + 0.21 * w, y + 0.4 * w, x + 0.78 * w, y + 0.64 * w), fill=255)
    add(icon, mask, WHITE)


def add_lines(icon, lines, colour, width):
    mask, pen = new_mask()
    for line in lines:
        pen.line(line, fill=255, width=width)
    add(icon, mask, colour)


def draw_icon(name, size):
    """Returns the named icon as a transparent image."""
    icon = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    if name == "sun":
        add_sun(icon, 120, 120, 56)
    elif name == "moon":
        add_moon(icon, 115, 120, 88)
    elif name == "partly cloudy day":
        add_sun(icon, 152, 88, 42)
        add_cloud(icon, 14, 98, 176)
    elif name == "partly cloudy night":
        add_moon(icon, 160, 78, 58)
        add_cloud(icon, 14, 98, 176)
    elif name == "cloudy":
        add_cloud(icon, 14, 50, 212)
    elif name == "fog":
        add_cloud(icon, 34, 14, 172)
        add_lines(icon, [(24, 158, 216, 158), (44, 190, 196, 190), (24, 222, 216, 222)], WHITE, 12)
    elif name == "rain":
        add_lines(icon, [(x + 18, 160, x, 222) for x in (58, 108, 158)], BLUE, 16)
        add_cloud(icon, 22, 18, 196)
    elif name == "snow":
        flakes = []
        for x, y in ((62, 186), (120, 206), (178, 186)):
            for i in range(3):
                dx, dy = 20 * math.cos(i * math.pi / 3), 20 * math.sin(i * math.pi / 3)
                flakes.append((x - dx, y - dy, x + dx, y + dy))
        add_lines(icon, flakes, WHITE, 8)
        add_cloud(icon, 22, 14, 196)
    elif name == "storm":
        add_cloud(icon, 22, 14, 196)
        mask, pen = new_mask()
        pen.polygon([(128, 104), (84, 172), (116, 172), (98, 230), (158, 152), (124, 152), (150, 104)], fill=255)
        add(icon, mask, YELLOW)
    else:
        raise ValueError(f"no icon called {name}")
    return icon.resize((size, size), Image.LANCZOS)
