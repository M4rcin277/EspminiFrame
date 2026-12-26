from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

from PIL import Image, ImageOps

ALLOWED_FORMATS = {"JPEG": ".jpg", "PNG": ".png"}
FRAME_SIZE = (320, 240)
PREVIEW_SIZE = (640, 480)


@dataclass(frozen=True)
class Crop:
    mode: str = "fill"  # fill: cały ekran, whole: całe zdjęcie z pasami
    x: int = 50  # procenty: 0 lewo, 100 prawo
    y: int = 50
    zoom: int = 100


class UnreadableImage(Exception):
    pass


class TooManyPixels(Exception):
    pass


# sprawdza, czy to prawdziwe zdjęcie i czy nie jest za duże
def check_image(file: BinaryIO, max_pixels: int) -> str:
    try:
        with Image.open(file, formats=list(ALLOWED_FORMATS)) as image:
            if image.width * image.height > max_pixels:
                raise TooManyPixels
            image.load()
            return ALLOWED_FORMATS[image.format]
    except Image.DecompressionBombError as error:
        raise TooManyPixels from error
    except (OSError, SyntaxError, ValueError) as error:
        raise UnreadableImage from error


def open_upright(source: Path) -> Image.Image:
    with Image.open(source) as image:
        # obrót zapisany przez telefon
        return ImageOps.exif_transpose(image).convert("RGB")


# wycina wybrany kawałek i zmniejsza do podanego rozmiaru
def apply_crop(image: Image.Image, size: tuple[int, int], crop: Crop) -> Image.Image:
    if crop.mode == "whole":
        return ImageOps.pad(image, size, color="black")

    ratio = size[0] / size[1]
    width = min(image.width, image.height * ratio)
    height = width / ratio

    width = width * 100 / crop.zoom
    height = height * 100 / crop.zoom

    left = (image.width - width) * crop.x / 100
    top = (image.height - height) * crop.y / 100
    right = min(left + width, image.width)
    bottom = min(top + height, image.height)

    return image.resize(size, Image.Resampling.LANCZOS, box=(left, top, right, bottom))


def make_preview(image: Image.Image, crop: Crop, target: Path | BinaryIO) -> None:
    preview = apply_crop(image, PREVIEW_SIZE, crop)
    preview.save(target, "JPEG", quality=85)


def make_frame_pixels(image: Image.Image, crop: Crop) -> bytes:
    # piksele RGB565 dla ekranu ramki, 2 bajty na punkt
    rgb = apply_crop(image, FRAME_SIZE, crop).tobytes()
    pixels = bytearray()
    for i in range(0, len(rgb), 3):
        red = rgb[i] >> 3  # zostaje 5 bitów
        green = rgb[i + 1] >> 2  # zostaje 6 bitów
        blue = rgb[i + 2] >> 3  # zostaje 5 bitów
        color = (red << 11) | (green << 5) | blue
        pixels.append(color >> 8)
        pixels.append(color & 0xFF)
    return bytes(pixels)
