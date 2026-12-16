#!/usr/bin/env python3
"""Draws the state name, weather icon and temperatures on a map."""

from PIL import Image, ImageDraw, ImageFont

import icons

font_file = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
icon_size = 130


def draw(source, output, state, weather, temperatures):
    """Draw the weather in the top-left corner and the state in the bottom-left one.
    Any label can be None to leave it out. weather is an icon name;
    temperatures is (current, high, low)."""
    image = Image.open(source).convert("RGB")
    pen = ImageDraw.Draw(image)
    big, small = ImageFont.truetype(font_file, 60), ImageFont.truetype(font_file, 40)

    def write(x, y, text, font):
        # A black outline keeps white text readable over bright clouds
        pen.text((x, y), text, font=font, anchor="lm", fill="white", stroke_width=4, stroke_fill="black")

    if state:
        write(24, image.height - 80, state, big)
    x, middle = 24, 80
    if weather:
        icon = icons.draw_icon(weather, icon_size)
        image.paste(icon, (x, middle - icon_size // 2), icon)
        x += icon_size + 16
    if temperatures:
        current, high, low = temperatures
        write(x, middle, f"{current}°", big)
        x += int(pen.textlength(f"{current}°", font=big)) + 20
        write(x, middle - 25, f"H {high}°", small)
        write(x, middle + 25, f"L {low}°", small)
    image.save(output)
