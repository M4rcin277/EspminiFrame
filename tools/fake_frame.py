# Udawana ramka do prób bez ESP32

import argparse
import hashlib
import json
import random
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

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
            "interval_s": 30, "order_mode": "newest", "playing": True,
            "show": {"nr": 0, "photo_id": None}, "photos": [],
        }
        if self.index_file.exists():
            self.index = json.loads(self.index_file.read_text("utf-8"))
        self.current = None
        self.changed_at = 0.0

    def request(self, path: str, data: dict | None = None) -> bytes:
        body = None if data is None else json.dumps(data).encode()
        headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
        request = urllib.request.Request(f"{self.server}/frame/{path}", body, headers)
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.read()

    def file_of(self, photo: dict) -> Path:
        return self.folder / f"{photo['id']}_{photo['sha256'][:8]}.565"

    def sync(self) -> None:
        new = json.loads(self.request("sync", {"photo_id": self.current}))
        for photo in new["photos"]:
            if not self.file_of(photo).exists():
                self.download(photo)

        needed = {self.file_of(photo) for photo in new["photos"]}
        for file in set(self.folder.glob("*.565")) - needed:
            file.unlink()

        old, self.index = self.index, new
        self.index_file.write_text(json.dumps(new), "utf-8")

        ids = [photo["id"] for photo in new["photos"]]
        if new["show"]["nr"] != old["show"]["nr"] and new["show"]["photo_id"] in ids:
            self.show(new["show"]["photo_id"])
        elif self.current not in ids:
            self.next_photo()
        elif new["photos"] != old["photos"]:
            self.draw()

    def download(self, photo: dict) -> None:
        content = self.request(f"photos/{photo['id']}")
        if hashlib.sha256(content).hexdigest() != photo["sha256"]:
            raise ValueError(f"zła suma zdjęcia {photo['id']}")
        temporary = self.folder / "pobieranie.tmp"
        temporary.write_bytes(content)
        temporary.replace(self.file_of(photo))
        print(f"Pobrano zdjęcie {photo['id']}")

    def next_photo(self) -> None:
        ids = [photo["id"] for photo in self.index["photos"] if photo["in_show"]]
        others = [photo_id for photo_id in ids if photo_id != self.current]
        if not ids:
            self.current = None
        elif self.index["order_mode"] == "random" and others:
            self.show(random.choice(others))
        elif self.current in ids:
            self.show(ids[(ids.index(self.current) + 1) % len(ids)])
        else:
            self.show(ids[0])

    def show(self, photo_id: int) -> None:
        self.current = photo_id
        self.changed_at = time.monotonic()
        self.draw()
        print(f"Na ekranie: zdjęcie {photo_id}")

    def draw(self) -> None:
        for photo in self.index["photos"]:
            if photo["id"] == self.current:
                pixels = self.file_of(photo).read_bytes()
                rgb565_to_image(pixels).save(self.folder / "ekran.png")

    def tick(self) -> None:
        time_is_up = time.monotonic() - self.changed_at >= self.index["interval_s"]
        if self.current is None or (self.index["playing"] and time_is_up):
            self.next_photo()


def rgb565_to_image(pixels: bytes) -> Image.Image:
    rgb = bytearray()
    for i in range(0, len(pixels), 2):
        value = int.from_bytes(pixels[i : i + 2], "big")
        rgb += bytes(((value >> 11) << 3, (value >> 5 & 0x3F) << 2, (value & 0x1F) << 3))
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
