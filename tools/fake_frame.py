# Udawana ramka do prób bez ESP32

import argparse
import hashlib
import json
import random
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image, ImageEnhance

SCREEN_SIZE = (320, 240)
SYNC_EVERY_S = 2


class FakeFrame:
    def __init__(self, server: str, token: str, folder: Path):
        self.server = server.rstrip("/")
        self.token = token
        self.folder = folder
        self.folder.mkdir(parents=True, exist_ok=True)
        self.index_file = folder / "index.json"
        self.index = {
            "interval_s": 30, "order_mode": "newest", "playing": True, "brightness": 100,
            "show": {"nr": 0, "photo_id": None}, "photos": [],
        }
        if self.index_file.exists():
            self.index = json.loads(self.index_file.read_text("utf-8"))
        self.current = None
        self.changed_at = 0.0

    def request(self, path: str, data: dict | None = None) -> bytes:
        body = None
        if data is not None:
            body = json.dumps(data).encode()
        headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
        request = urllib.request.Request(f"{self.server}/frame/{path}", body, headers)
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.read()

    def file_of(self, photo: dict) -> Path:
        return self.folder / f"{photo['id']}_{photo['sha256'][:8]}.565"

    # pyta serwer o zmiany i od razu je stosuje
    def sync(self) -> None:
        old = self.index
        new = json.loads(self.request("sync", {"photo_id": self.current}))
        self.update_files(new["photos"])
        self.index = new
        self.index_file.write_text(json.dumps(new), "utf-8")

        ids = []
        for photo in new["photos"]:
            ids.append(photo["id"])

        command = new["show"]
        if command["nr"] != old["show"]["nr"] and command["photo_id"] in ids:
            self.show(command["photo_id"])
        elif self.current not in ids:
            self.next_photo()
        elif new["photos"] != old["photos"] or new["brightness"] != old.get("brightness"):
            self.draw()

    # pobiera nowe zdjęcia i kasuje niepotrzebne
    def update_files(self, photos: list[dict]) -> None:
        needed = []
        for photo in photos:
            file = self.file_of(photo)
            needed.append(file)
            if not file.exists():
                self.download(photo)

        for file in self.folder.glob("*.565"):
            if file not in needed:
                file.unlink()

    def download(self, photo: dict) -> None:
        content = self.request(f"photos/{photo['id']}")
        if hashlib.sha256(content).hexdigest() != photo["sha256"]:
            raise ValueError(f"zła suma zdjęcia {photo['id']}")
        temporary = self.folder / "pobieranie.tmp"
        temporary.write_bytes(content)
        temporary.replace(self.file_of(photo))
        print(f"Pobrano zdjęcie {photo['id']}")

    def next_photo(self) -> None:
        ids = []
        for photo in self.index["photos"]:
            if photo["in_show"]:
                ids.append(photo["id"])

        if len(ids) == 0:
            self.current = None
        elif self.current not in ids:
            self.show(ids[0])
        elif self.index["order_mode"] == "random":
            if len(ids) > 1:
                ids.remove(self.current)
            self.show(random.choice(ids))
        else:
            position = ids.index(self.current) + 1
            self.show(ids[position % len(ids)])

    def show(self, photo_id: int) -> None:
        self.current = photo_id
        self.changed_at = time.monotonic()
        self.draw()
        print(f"Na ekranie: zdjęcie {photo_id}")

    # zamiast na ekran zapisuje obraz do pliku
    def draw(self) -> None:
        for photo in self.index["photos"]:
            if photo["id"] == self.current:
                pixels = self.file_of(photo).read_bytes()
                image = rgb565_to_image(pixels)
                # prawdziwa ramka przyciemni podświetlenie, tu przyciemniamy obraz
                brightness = self.index.get("brightness", 100)
                image = ImageEnhance.Brightness(image).enhance(brightness / 100)
                image.save(self.folder / "ekran.png")

    # zmienia zdjęcie, gdy minie czas
    def tick(self) -> None:
        time_is_up = time.monotonic() - self.changed_at >= self.index["interval_s"]
        if self.current is None or (self.index["playing"] and time_is_up):
            self.next_photo()


def rgb565_to_image(pixels: bytes) -> Image.Image:
    rgb = bytearray()
    for i in range(0, len(pixels), 2):
        color = pixels[i] * 256 + pixels[i + 1]
        rgb.append((color >> 11) << 3)  # czerwony
        rgb.append(((color >> 5) & 0x3F) << 2)  # zielony
        rgb.append((color & 0x1F) << 3)  # niebieski
    return Image.frombytes("RGB", SCREEN_SIZE, bytes(rgb))


def main() -> None:
    parser = argparse.ArgumentParser(description="Udawana ramka")
    parser.add_argument("--token", required=True, help="token ramki z okna serwera")
    parser.add_argument("--server", default="http://localhost:8000")
    parser.add_argument("--folder", type=Path, default=Path(__file__).parent / "fake_frame")
    options = parser.parse_args()

    frame = FakeFrame(options.server, options.token, options.folder)
    print("Udawana ramka działa. Ctrl+C kończy.")
    while True:
        before = frame.current
        try:
            frame.sync()
        except urllib.error.HTTPError as error:
            print("Zły token." if error.code == 401 else f"Serwer odpowiedział: {error}")
        except (OSError, ValueError) as error:
            print(f"Brak połączenia, pokaz działa dalej ({error})")
        frame.tick()
        if frame.current == before:
            time.sleep(SYNC_EVERY_S)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Koniec.")
