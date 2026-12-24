from PIL import Image

from app.images import PREVIEW_SIZE, make_preview


def is_close(color, expected):
    return all(abs(a - b) < 40 for a, b in zip(color, expected))


def test_sideways_phone_photo_is_rotated(tmp_path):
    photo = Image.new("RGB", (800, 600), "blue")
    photo.paste("red", (0, 0, 400, 600))
    exif = Image.Exif()
    exif[0x0112] = 6
    photo.save(tmp_path / "in.jpg", exif=exif)

    make_preview(tmp_path / "in.jpg", tmp_path / "out.jpg")

    with Image.open(tmp_path / "out.jpg") as preview:
        assert preview.size == PREVIEW_SIZE
        assert is_close(preview.getpixel((320, 20)), (255, 0, 0))
        assert is_close(preview.getpixel((320, 460)), (0, 0, 255))
        assert not preview.getexif()


def test_wide_photo_is_cropped_not_stretched(tmp_path):
    photo = Image.new("RGB", (1200, 300), "green")
    photo.paste("red", (400, 0, 800, 300))
    photo.save(tmp_path / "in.png")

    make_preview(tmp_path / "in.png", tmp_path / "out.jpg")

    with Image.open(tmp_path / "out.jpg") as preview:
        assert is_close(preview.getpixel((10, 240)), (255, 0, 0))
        assert is_close(preview.getpixel((630, 240)), (255, 0, 0))
