# Włącza serwer i udawaną ramkę, Ctrl+C kończy

import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
SERVER_DIR = TOOLS_DIR.parent / "server"
START_TIMEOUT_S = 20

sys.path.insert(0, str(SERVER_DIR))
from app import db  # noqa: E402
from app.config import load_settings  # noqa: E402


# sprawdza, czy serwer już działa
def responds(address: str) -> bool:
    try:
        with urllib.request.urlopen(f"{address}/health", timeout=1):
            return True
    except OSError:
        return False


def main() -> None:
    settings = load_settings()
    address = f"http://localhost:{settings.port}"
    if responds(address):
        raise SystemExit("Serwer już działa w innym oknie. Zakończ go tam (Ctrl+C) i spróbuj ponownie.")

    programs = [subprocess.Popen([sys.executable, "-m", "app.main"], cwd=SERVER_DIR)]
    try:
        deadline = time.monotonic() + START_TIMEOUT_S
        while not responds(address):
            if programs[0].poll() is not None or time.monotonic() > deadline:
                raise SystemExit("Serwer nie ruszył. Powód jest wyżej.")

        db.init_db(settings.db_file)
        token = db.get_frame().frame_token
        programs.append(subprocess.Popen(
            [sys.executable, TOOLS_DIR / "fake_frame.py", f"--token={token}", "--server", address]
        ))
        webbrowser.open(address)
        programs[0].wait()
    except KeyboardInterrupt:
        pass
    finally:
        for program in programs:
            program.terminate()


if __name__ == "__main__":
    main()
