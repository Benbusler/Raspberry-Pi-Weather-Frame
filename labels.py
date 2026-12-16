#!/usr/bin/env python3
"""Draws the state name and weather icon on a map."""

from PIL import Image, ImageDraw, ImageFont

import icons

font_file = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
icon_size = 130


def draw(source, output, state, weather):
    """Draw in the bottom-left corner. Either label can be None to leave it out."""
    image = Image.open(source).convert("RGB")
    pen = ImageDraw.Draw(image)
    x, middle = 24, image.height - 80
    if state:
        font = ImageFont.truetype(font_file, 60)
        # A black outline keeps white text readable over bright clouds
        pen.text((x, middle), state, font=font, anchor="lm", fill="white", stroke_width=4, stroke_fill="black")
        x += int(pen.textlength(state, font=font)) + 24
    if weather:
        icon = icons.draw_icon(weather, icon_size)
        image.paste(icon, (x, middle - icon_size // 2), icon)
    image.save(output)
