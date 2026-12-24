import io

import pytest
from PIL import Image

from app.images import PREVIEW_SIZE, Crop, apply_crop, make_frame_pixels, make_preview, open_upright


def is_close(color, expected):
    # JPEG lekko zmienia kolory
    return all(abs(a - b) < 40 for a, b in zip(color, expected))


def three_colors():
    image = Image.new("RGB", (900, 300), (0, 255, 0))
    image.paste("red", (300, 0, 600, 300))
    image.paste("blue", (600, 0, 900, 300))
    return image


def test_sideways_phone_photo_is_rotated(tmp_path):
    # EXIF 6: obróć o 90° w prawo
    photo = Image.new("RGB", (800, 600), "blue")
    photo.paste("red", (0, 0, 400, 600))
    exif = Image.Exif()
    exif[0x0112] = 6
    photo.save(tmp_path / "in.jpg", exif=exif)

    image = open_upright(tmp_path / "in.jpg")

    assert image.size == (600, 800)
    assert is_close(image.getpixel((300, 20)), (255, 0, 0))
    assert is_close(image.getpixel((300, 780)), (0, 0, 255))


@pytest.mark.parametrize("x, expected", [(0, (0, 255, 0)), (100, (0, 0, 255))])
def test_crop_position_moves_the_picture(x, expected):
    result = apply_crop(three_colors(), (320, 240), Crop(x=x))

    assert is_close(result.getpixel((160 if x else 100, 120)), expected)


def test_zoom_shows_smaller_part():
    result = apply_crop(three_colors(), (320, 240), Crop(zoom=300))

    assert is_close(result.getpixel((5, 5)), (255, 0, 0))
    assert is_close(result.getpixel((315, 235)), (255, 0, 0))


def test_whole_photo_has_black_bars():
    result = apply_crop(three_colors(), (320, 240), Crop(mode="whole"))

    assert result.getpixel((160, 5)) == (0, 0, 0)
    assert is_close(result.getpixel((10, 120)), (0, 255, 0))
    assert is_close(result.getpixel((310, 120)), (0, 0, 255))


@pytest.mark.parametrize("size", [(1, 1), (333, 777), (4001, 3001)])
def test_every_corner_of_crop_works(size):
    for x, y, zoom in [(0, 0, 100), (100, 100, 100), (100, 100, 137), (33, 67, 300)]:
        assert apply_crop(Image.new("RGB", size), (320, 240), Crop("fill", x, y, zoom))


def test_preview_is_jpeg_without_exif():
    file = io.BytesIO()
    make_preview(three_colors(), Crop(), file)

    with Image.open(file) as preview:
        assert preview.format == "JPEG"
        assert preview.size == PREVIEW_SIZE
        assert not preview.getexif()


@pytest.mark.parametrize(
    "color, expected",
    [("red", b"\xf8\x00"), ("lime", b"\x07\xe0"), ("blue", b"\x00\x1f"), ("white", b"\xff\xff")],
)
def test_frame_pixels(color, expected):
    pixels = make_frame_pixels(Image.new("RGB", (640, 480), color), Crop())

    assert pixels == expected * 320 * 240
    assert len(pixels) == 153_600
