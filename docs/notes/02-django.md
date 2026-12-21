# Django – podstawy w projekcie

## Codzienne uruchamianie
1. Docker Desktop → `docker compose up -d` (baza, Redis, S3)
2. Terminal 1: `.\.venv\Scripts\Activate.ps1` → `python manage.py runserver` (zostaje otwarty)
3. Terminal 2: aktywuj venv → komendy robocze
Panel admina: http://127.0.0.1:8000/admin

Rozpoznawanie problemu:
- "nie można połączyć się z witryną" → nie działa runserver
- strona działa, ale `OperationalError: connection refused` → nie działa Docker/baza

## Wirtualne środowisko (venv)
Osobny zestaw bibliotek tylko dla tego projektu, żeby wersje nie mieszały się
z innymi projektami ani z systemowym Pythonem. Aktywny venv = `(.venv)` w prompcie.
Biblioteki zapisane w `requirements.txt`, instalacja: `pip install -r requirements.txt`.

## 1. Projekt a aplikacja
- **Projekt (`config/`)** – konfiguracja całości: ustawienia (`settings.py`),
  główne adresy URL (`urls.py`), punkt startowy serwera. Jest jeden.
- **Aplikacja (`catalog/`)** – moduł z konkretną funkcją: modele, panel admina,
  logika. Może ich być wiele (później np. `transcription`, `warehouse`).
- Aplikacja działa dopiero po dopisaniu do `INSTALLED_APPS`.
- Kolejność: najpierw `startapp`, potem dopisanie do `INSTALLED_APPS`
  (Django przy każdej komendzie importuje aplikacje z listy – jeśli folderu
  jeszcze nie ma, wywala `ModuleNotFoundError`).

## Konfiguracja przez .env
- Hasła i ustawienia są w `.env` (nie w kodzie, nie w repo).
- `load_dotenv()` wczytuje `.env` do zmiennych środowiskowych.
- `os.environ["X"]` – brak zmiennej = błąd od razu (celowo, dla haseł).
- `os.environ.get("X", "domyślna")` – gdy jest sensowna wartość domyślna.
- Zmienne środowiskowe to zawsze tekst → `DEBUG = ... == "1"`, bo `bool("0")` to True.
- `USE_TZ = True` – daty zapisywaneróżne strefy czasowe.
- `POSTGRES_HOST=localhost` teraz; gdy Django trafi do kontenera → `postgres`.

## 2. Migracje
- Model w Pythonie opisuje, jak ma wyglądać tabela. Migracja to plik
  z instrukcjami, jak doprowadzić bazę do tego stanu.
- `makemigrations` – porównuje modele z poprzednimi migracjami, tworzy nowy plik
  (np. `catalog/migrations/0001_ini
- `sqlmigrate catalog 0001` – pokazuje SQL, który zostanie wykonany.
- `migrate` – wykonuje migracje na bazie.
- Pliki migracji idą do repo, bo to. Każdy,
  kto sklonuje repo, odtworzy identyczną bazę jednym `migrate`.
  Bez nich każdy miałby inną bazę.

## 3. Model danych

    Source (źródło danych)
      │ 1

- **TimeStampedModel** – abstrakcyjna klasa bazowa z `created_at` i `updated_at`.
  Nie ma własnej tabeli, dokleja pola do modeli, które z niej dziedziczą.
- **Source** – źródło danych (iTunes API, Polskie Radio...). Typ: API / HTML / SPA.
  `config` (JSON) = parametry specyficzne dla źródła (kraj, hasła, klucze).
  `slug` = krótka nazwa, po której kod znajduje konektor.
- **Podcast** – podcast lub audycja znaleziona w źródle. Ma `feed_url` (adres RSS).
- **Episode** – odcinek. `guid` = unikalny identyfikator z RSS.
  `audio_url` = skąd pobrać, `audio_object_key` = gdzie leży w S3.
  `status` = etap przetwarzania: new → downloaded → transcribed (albo failed).
  Status ma indeks, bo workery będą ciągle szukać odcinków "new".
- **FetchRun** – dziennik każdego uruchomienia: start, koniec, status, ile rekordów,
  błąd. Z tego powstaną pomiary do eksperymentów.

Pojęcia:
- `ForeignKey` – relacja "wiele do jednego" (wiele odcinków → jeden podcast).
- `related_name="episodes"` – dostę.episodes.all()`.
- `TextChoices` – lista dozwolonych wartości; w bazie krótki tekst, w panelu etykieta,
  w kodzie `Episode.Status.NEW` zamiast podatnego na literówki "new".
- `null=True` – baza może trzymać NULL; `blank=True` – formularz pozwala zostawić puste.
- `PositiveBigIntegerField` dla rozmiaru pliku – zwykły Integer kończy się na ~2,1 GB.

## 4. Unikalność Podcast w obrębie
ymusić unikalność globalnie, musiałbym już przy pobieraniu wiedzieć,
  że dwa różne rekordy to ten sam podcast – a to trudny problem (różne tytuły,
  literówki) i nie powinien blokować zapisu surowych danych.

## 5. PROTECT a CASCADE (`on_delete`)
Co zrobić z rekordami powiązanymi, gdy usuwam rekord "nadrzędny":
- **CASCADE** – usuń też powiązane. Podcast → jego odcinki. Odcinek bez podcastu
  nie ma sensu.
- **PROTECT** – zablokuj usunięcie, dopóki istnieją powiązane. Source → podcasty.
  Ochrona przed przypadkowym skasowaniem tysięcy rekordów jednym kliknięciem.
- (są też SET_NULL – ustaw puste, i SET_DEFAULT)

## Panel admina
- `@admin.register(Model)` – model
isplay` – kolumny, `list_filter` – filtry, `search_fields` – wyszukiwarka.
- `autocomplete_fields` – wyszukiwanie zamiast listy z tysiącami pozycji
  (wymaga `search_fields` w adminie modelu docelowego).
- `podcast__source` – podwójne podkreślenie = przejście przez relację.
- `__str__` w modelu – jak obiekt wyświetla się w panelu
  (bez niego: "Source object (1)").
- Walidatory haseł (`AUTH_PASSWORD_VALIDATORS`) – długość, podobieństwo do loginu,
  popularne hasła. Lokalnie słabe hasło OK, publicznie nie.

## Błędy, na które trafiłem
- `ModuleNotFoundError: No module named 'catalog'` – dopisałem aplikację do
  INSTALLED_APPS przed `startapp`.
- `NameError: name 'Kind' is not defined` – złe wcięcie: pola modelu wpadły do
  wnętrza klasy `Kind`. W Pythonie lasy należy kod.
