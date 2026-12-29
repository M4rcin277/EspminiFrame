# EspMiniFrame

Domowa ramka na zdjęcia. Zdjęcia dodaje się z telefonu lub komputera przez stronę internetową, a ramka z ESP32-C3 pobiera je przez Wi-Fi i pokazuje na ekranie. Całość działa w domowej sieci, bez chmury i zakładania konta.

Projekt składa się z trzech części: serwera w Pythonie, strony w JavaScripcie i programu na mikrokontroler.

## Stan projektu

| Część | Stan |
|---|---|
| Serwer | działa |
| Strona | działa |
| Symulator ramki | działa |
| Program na ESP32-C3 | w trakcie |

Symulator to skrypt w Pythonie, który łączy się z serwerem tak, jak będzie to robić płytka. Dzięki niemu projekt można uruchomić bez sprzętu.

## Funkcje

- dodawanie zdjęć JPG i PNG, także przez przeciągnięcie
- kadrowanie z podglądem
- galeria z zaznaczaniem wielu zdjęć
- pokaz slajdów: czas, kolejność, pauza, następne i poprzednie zdjęcie
- podgląd tego, co jest teraz na ramce
- wygląd dopasowany do telefonu i komputera, jasny i ciemny

## Jak to się łączy

```mermaid
flowchart LR
    S[Strona w przeglądarce] <-->|HTTP, JSON| B[Serwer FastAPI]
    B <--> DB[(SQLite)]
    B <--> P[Pliki zdjęć]
    R[Ramka ESP32-C3] <-->|HTTP przez Wi-Fi| B
    R <--> K[Karta SD]
    R --> E[Ekran 320x240]
```

Strona i ramka nie łączą się ze sobą bezpośrednio. Obie pytają serwer, a on przechowuje zdjęcia i ustawienia.

## Droga zdjęcia

```mermaid
sequenceDiagram
    participant S as Strona
    participant B as Serwer
    participant R as Ramka
    S->>B: wysyła zdjęcie
    B->>B: sprawdza, przycina, zapisuje
    B-->>S: zdjęcie dodane
    R->>B: pyta o zmiany
    B-->>R: lista zdjęć i ustawienia
    R->>B: prosi o brakujące zdjęcie
    B-->>R: gotowy obraz
    R->>R: zapisuje i pokazuje
```

- **Obróbka na serwerze.** ESP32-C3 ma mało pamięci, więc serwer sam zmniejsza zdjęcie do 320x240 i zamienia je na RGB565, czyli format, który rozumie ekran.
- **Sumy SHA-256.** Ramka porównuje je z zapisanymi plikami i pobiera tylko nowe lub zmienione zdjęcia.
- **Synchronizacja odporna na zakłócenia.** Gdy zniknie Wi-Fi lub serwer, pokaz działa dalej z zapisanych zdjęć. Przerwane albo uszkodzone pobieranie nie psuje tego, co już jest w ramce, a po powrocie połączenia ramka sama dociąga zmiany.
- **Dostęp.** Strona otwiera się przez link z losowym kluczem, a ramka używa osobnego tokena.

## Budowa serwera

```mermaid
flowchart TD
    A[routes: adresy API] --> B[services: logika]
    B --> C[db: baza danych]
    B --> D[images: obróbka zdjęć]
```

| Folder | Zawartość |
|---|---|
| `server/app/routes/` | odbieranie zapytań od strony i ramki |
| `server/app/services/` | logika: zdjęcia, pokaz, dostęp |
| `server/tests/` | testy |
| `web/` | strona: HTML, CSS i JavaScript |
| `firmware/` | program na ESP32-C3 |
| `tools/` | symulator ramki i skrypt startowy |

## Technologie

| Część | Użyte |
|---|---|
| Serwer | Python, FastAPI, SQLAlchemy, SQLite, Pillow |
| Strona | HTML, CSS, JavaScript bez frameworka |
| Ramka | ESP32-C3, C++, PlatformIO |
| Testy | pytest |

## Uruchomienie

Potrzebny jest Python (projekt powstaje na wersji 3.14). Windows, PowerShell:

```powershell
git clone https://github.com/M4rcin277/EspminiFrame.git
cd EspminiFrame\server
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
Copy-Item config.example.toml config.toml
.venv\Scripts\python ..\tools\start.py
```

Uruchomi się serwer z symulatorem ramki i otworzy się strona http://localhost:8000. Link na telefon jest w oknie serwera. Telefon musi być w tej samej sieci Wi-Fi.

Testy:

```powershell
.venv\Scripts\python -m pytest
```

## Plany

- [ ] ekran i karta SD na ESP32-C3
- [ ] pokaz zdjęć z karty
- [ ] pobieranie zdjęć przez Wi-Fi
- [ ] pomiar baterii
