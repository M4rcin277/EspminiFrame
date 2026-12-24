from pathlib import Path
from typing import BinaryIO

from PIL import Image, ImageOps

PREVIEW_SIZE = (640, 480)
ALLOWED_FORMATS = {"JPEG": ".jpg", "PNG": ".png"}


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


def make_preview(source: Path, target: Path) -> None:
    with Image.open(source) as image:
        upright = ImageOps.exif_transpose(image).convert("RGB")
        ImageOps.fit(upright, PREVIEW_SIZE).save(target, "JPEG", quality=85)
