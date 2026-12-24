# server

Serwer w Pythonie (FastAPI). Przechowuje zdjęcia i udostępnia stronę.

## Uruchomienie
W folderze `server`, PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
Copy-Item config.example.toml config.toml
.venv\Scripts\python ..\tools\start.py
```

Strona: http://localhost:8000

Link na telefon wypisuje się przy starcie serwera. Telefon musi być w tej samej sieci Wi-Fi.

## Testy
```powershell
.venv\Scripts\python -m pytest
```
