# server

Serwer w Pythonie (FastAPI). Przechowuje zdjęcia i udostępnia stronę.

## Uruchomienie
W folderze `server`, PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
Copy-Item config.example.toml config.toml
.venv\Scripts\python -m app.main
```

Strona: http://localhost:8000

## Testy
```powershell
.venv\Scripts\python -m pytest
```
