# tools

- `start.py` - uruchamia serwer i udawaną ramkę
- `fake_frame.py` - udawana ramka do testów bez ESP32

Sama ramka (w folderze `server`, token wypisuje serwer przy starcie):

```powershell
.venv\Scripts\python ..\tools\fake_frame.py --token=TOKEN
```

Obraz z ramki zapisuje się w `tools/fake_frame/ekran.png`.
