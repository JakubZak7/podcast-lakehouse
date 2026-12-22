## 2026-12-21, gdzieś koło 22 xD

**Cel:** wybrać temat i postawić podstawowe usługi.

- Temat: podcasty i audycje radiowe + transkrypcja audio
  (RTX 4070 12 GB, 350 GB dysku + 400 GB Google Drive, 1 osoba, termin 15.01).
- Docker Compose: PostgreSQL 16, Redis 7, magazyn S3.

**Problemy:**
- Błąd YAML `did not find expected '-' indicator` – brak cudzysłowu w linii 44.
  Parser wskazał linię 42 (początek bloku), a nie miejsce błędu.
- Healthcheck MinIO przez `curl` by nie działał – nowe obrazy nie mają curl.
- Obrazy MinIO zniknęły z Docker Hub i quay.io (firma wycofała darmowe obrazy).
  Przetestowane alternatywy: SeaweedFS (S3 przyjmował zapytania bez klucza)
  i RustFS (działa, odrzuca zapytania bez klucza) → wybór RustFS (ADR 0001).

**Wnioski:**
- Przypinać wersje obrazów i sprawdzać, czy obraz istnieje, zanim zbuduje się
  na nim architekturę.
- Trzymać się standardowych interfejsów (S3), żeby dało się wymienić dostawcę.

---

## 2026-12-21, 00:10

**Cel:** projekt Django połączony z bazą, pierwsze modele.

- Django 5.2 lokalnie w venv, połączenie z PostgreSQL w Dockerze przez `.env`.
- Aplikacja `catalog`, modele: `Source`, `Podcast`, `Episode`, `FetchRun`.
- Panel admina z filtrami i wyszukiwarką.

**Problemy:**
- `ModuleNotFoundError: No module named 'catalog'` – dopisałem aplikację do
  `INSTALLED_APPS` przed `startapp`. Każda komenda `manage.py` najpierw ładuje
  aplikacje z listy.
- `NameError: name 'Kind' is not defined` – złe wcięcie, pola modelu `Source`
  wpadły do wnętrza klasy `Kind`.
- `runserver` przestał działać po zamknięciu terminala – serwer działa tylko
  w otwartym oknie.

**Decyzje:**
- `Podcast` unikalny w obrębie źródła `(source, external_id)`, nie globalnie –
  łączenie duplikatów między źródłami to osobny krok ETL.
- `Episode` ma na razie 4 statusy; stany pośrednie (downloading, transcribing)
  dodam, gdy pojawią się równoległe workery.

---

## 2026-12-22, 00:45

**Cel:** pierwsze źródło danych end-to-end, celowo naiwnie (synchronicznie).

- `PodcastRecord` – wspólny format rekordu dla wszystkich źródeł.
- `BaseConnector` – interfejs: `fetch()` (sieć) i `parse()` (tłumaczenie danych).
- `ITunesConnector` – wyszukiwanie po hasłach z `Source.config["terms"]`.
- Rejestr `CONNECTORS` (slug → klasa) i komenda `python manage.py fetch_source <slug>`.

**Wyniki:**
- 2 hasła (historia, nauka) → 155 podcastów (100 + 55), czas 0,8 s.
- Drugie uruchomienie: `nowe=0` → idempotencja działa (`update_or_create`).

**Problemy:**
- `NotImplementedError` z `base.py` mimo dopisanego `parse` – konsola
  `manage.py shell` trzymała starą wersję modułu. Po zmianie kodu restart konsoli.
- Zapomniałem liczników i ustawienia statusu SUCCESS – dane zapisały się
  poprawnie, ale `FetchRun` raportował `running` i 0 rekordów.
  Zostawiłem ten wpis w bazie jako dowód błędu.

**Obserwacje o źródle:**
- Max 100 wyników na hasło, mimo `limit=200`.
- Brak informacji o języku (`country` to kraj sklepu, nie język podcastu).
- 1 podcast bez `feed_url` → nie da się pobrać jego odcinków.

**Wnioski:**
- Kod mierzący (liczniki, statusy) trzeba testować tak samo jak kod, który
  „coś robi” – inaczej pomiary będą fałszywe.
- Traceback pokazuje plik, z którego pochodzi błąd – to często wskazuje przyczynę.


## 2026-12-22, 13:00

**Cel:** pomiar pierwszego źródła na większej liczbie haseł.

**Wyniki (10 haseł):**
- widziane=594, nowe=429, czas=7,2 s; w bazie 584 unikalne podcasty.
- Duplikaty między hasłami: ok. 10 (1,7%).
- Dla porównania 2 hasła: 155 podcastów, 0,8 s.

**Wnioski:**
- Hasła tematyczne słabo się pokrywają, więc nowe hasła dają głównie nowe podcasty.
- Czas rośnie szybciej niż liczba haseł (5x haseł, 9x czasu) – do zbadania,
  ile zajmuje sieć, a ile zapis do bazy.

**Następny krok:** pobieranie odcinków z RSS.


## 2026-12-22, 15:15

**Cel:** pobieranie odcinków z RSS.

- `catalog/connectors/rss.py` (parser) i komenda `fetch_episodes`.

**Wyniki:**
- 5 feedów: 617 odcinków, 6,9 s; powtórka: nowe=0, 6,0 s.
- 20 feedów: 2429 odcinków, 22,4 s, 1 błąd.
- 100 feedów: 17 504 odcinki, 154 s, 1 błąd (404, martwy feed).
- Audio: ok. 953 GB (16 368 odcinków z rozmiarem), ok. 13 700 h nagrań.

**Wnioski:**
- Całe audio się nie zmieści (mam 750 GB) – trzeba wybierać odcinki.
- Powtórka bez nowości trwa prawie tyle samo co pierwszy import.

**Następny krok:** równoległe pobieranie (Celery + Redis).


## 2026-12-22, 16:15

**Cel:** dokończyć etap 3: surowy XML w S3 i pobieranie przyrostowe.

- `catalog/storage.py` (boto3 + RustFS), klucze `rss/<id>/<czas UTC>.xml`.
- Pola `feed_etag` i `feed_last_modified`, obsługa odpowiedzi 304.

**Wyniki (5 feedów, Wi-Fi):**
- z pobraniem treści: 6,7–8,2 s; wszystko 304: 0,9 s.
- Koszt zapisu do S3 niemierzalny przy takim rozrzucie – powtórzyć na kablu.

**Problemy:**
- `client.put` zamiast `put_object`.

**Uwagi:**
- Po poprawce parsera 304 nie pobierze feedu ponownie – trzeba przetworzyć
  pliki z S3 albo wyczyścić `feed_etag` i `feed_last_modified`.


## 2026-12-22

**Cel:** sprawdzić źródła (etap 2).

- Karty w `docs/sources.md`: Polskie Radio, Radio Kraków, Radio 357,
  Nowy Świat, iTunes, RSS.
- Radio 357 ma ukryte API z listą bez logowania.
- Polskie Radio w regulaminie zabrania zapisywania materiałów.
- Zostały Podcast Index i Spotify/Apple.