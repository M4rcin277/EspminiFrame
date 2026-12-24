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


def apply_crop(image: Image.Image, size: tuple[int, int], crop: Crop) -> Image.Image:
    if crop.mode == "whole":
        return ImageOps.pad(image, size, color="black")

    ratio = size[0] / size[1]
    width = min(image.width, image.height * ratio) * 100 / crop.zoom
    height = width / ratio
    left = (image.width - width) * crop.x / 100
    top = (image.height - height) * crop.y / 100
    box = (left, top, min(left + width, image.width), min(top + height, image.height))
    return image.resize(size, Image.Resampling.LANCZOS, box=box)


def make_preview(image: Image.Image, crop: Crop, target: Path | BinaryIO) -> None:
    apply_crop(image, PREVIEW_SIZE, crop).save(target, "JPEG", quality=85)


def make_frame_pixels(image: Image.Image, crop: Crop) -> bytes:
    rgb = apply_crop(image, FRAME_SIZE, crop).tobytes()
    pixels = bytearray()
    for i in range(0, len(rgb), 3):
        red, green, blue = rgb[i : i + 3]
        value = (red >> 3) << 11 | (green >> 2) << 5 | blue >> 3
        pixels += value.to_bytes(2, "big")
    return bytes(pixels)
