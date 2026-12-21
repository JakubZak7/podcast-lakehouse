## iTunes Search API
- Publiczne API Apple do przeszukiwania katalogu (podcasty, muzyka, aplikacje).
- Darmowe, bez rejestracji i bez klucza.
- Adres: `https://itunes.apple.com/search`
- Test w przeglądarce:
  `https://itunes.apple.com/search?term=historia&country=PL&media=podcast&limit=3`

### Parametry
| Parametr | Znaczenie | U nas |
|---|---|---|
| `term` | szukane hasło | z `config["terms"]` |
| `country` | kraj sklepu | PL |
| `media` | typ treści | podcast |
| `limit` | max liczba wyników | 200 (realnie dostajemy max 100) |

### Pola, które zapisujemy
| PodcastRecord | iTunes | Znaczenie |
|---|---|---|
| external_id | collectionId | ID podcastu w Apple |
| title | collectionName | tytuł |
| author | artistName | autor |
| feed_url | feedUrl | adres RSS z odcinkami – najważniejsze pole |
| website_url | collectionViewUrl | strona w Apple Podcasts |
| image_url | artworkUrl600 | okładka 600x600 |
| categories | genres (bez "Podcasts") | kategorie |

Pomijamy: trackId/trackName (duplikaty collection*, pozostałość po muzyce),
ceny, mniejsze okładki. Na razie pomijamy trackCount i releaseDate.

### Ograniczenia źródła
- Nie ma listy "wszystkie podcasty" – tylko wyszukiwanie po hasłach.
  Co znajdę, zależy od tego, jakie hasła wymyślę.
- Max 100 wyników na hasło, mimo `limit=200`.
- Nieoficjalny limit ok. 20 zapytań na minutę.
- Brak języka podcastu; `country` to kraj sklepu.
- Zdarzają się podcasty bez `feedUrl`.

## Wzorzec konektora

    Źródło (JSON/HTML) → fetch() → surowe dane → parse() → PodcastRecord → baza

- **PodcastRecord** (`@dataclass`) – wspólny format. Każde źródło tłumaczy swoje
  dane na ten format, reszta systemu nie wie, skąd przyszły dane.
  - pola bez wartości domyślnej są wymagane (external_id, title)
  - `field(default_factory=list)` zamiast `= []`, żeby każdy rekord miał
    własną listę
- **BaseConnector** – szablon z dwiema metodami:
  - `fetch()` – pobiera surowe dane (internet)
  - `parse(raw)` – tłumaczy na PodcastRecord (bez internetu, da się testować
    na zapisanym pliku)
  - `raise NotImplementedError` – klasa pochodna musi nadpisać metodę
- **ITunesConnector(BaseConnector)** – dziedziczy `__init__`, nadpisuje
  fetch i parse.
- **Rejestr CONNECTORS** – słownik slug → klasa. Nowe źródło = nowa klasa
  + jedna linia w rejestrze.

## Kod konektora – ważne szczegóły
- `requests.get(url, params=..., timeout=30)`
  - `params` – requests sam buduje `?term=...&country=...` i koduje polskie znaki
  - `timeout` – bez niego zawieszony serwer zawiesza program na zawsze
- `response.raise_for_status()` – kod 4xx/5xx = wyjątek zamiast cichego błędu
- `item["collectionId"]` – brak pola = błąd (pole wymagane)
- `item.get("feedUrl", "")` – brak pola = pusty tekst (pole opcjonalne)
- `str(...)` dla ID – inne źródła mają ID tekstowe
- `[g for g in genres if g != "Podcasts"]` – list comprehension, pierwsze
  czyszczenie danych

## Komenda fetch_source
`python manage.py fetch_source itunes-search-api`

- Pliki w `catalog/management/commands/` stają się komendami `manage.py`.
- Kolejność działania:
  1. znajdź `Source` po slugu i klasę w `CONNECTORS`
  2. utwórz `FetchRun` (przed pobieraniem – ślad zostaje nawet przy awarii)
  3. fetch → parse → zapis każdego rekordu
  4. zapisz status, liczniki, czas
- `update_or_create(source=..., external_id=..., defaults=data)`
  – jest rekord → aktualizuje, nie ma → tworzy. Zwraca `(obiekt, created)`.
  Dzięki temu ponowne uruchomienie nie dubluje danych = **idempotencja**.
- `try / except / finally`
  - except: zapisz błąd w FetchRun i rzuć go dalej (`raise`), żeby nie zniknął
  - finally: wykonuje się zawsze – zapis czasu zakończenia i podsumowanie
- `time.perf_counter()` – precyzyjny stoper do pomiarów

## Celowe słabości (do poprawy w kolejnych etapach)
1. fetch() pobiera wszystko, zanim cokolwiek zapisze – błąd przy ostatnim
   haśle = utrata wszystkich wyników
2. zapytania idą jedno po drugim, program głównie czeka na sieć
3. każdy rekord = osobne zapytanie do bazy
4. brak ponawiania i limitu tempa zapytań
5. surowa odpowiedź nie jest nigdzie zapisywana (będzie w S3)

## Praktyczne
- Po zmianie kodu restart `manage.py shell` (moduł jest wczytywany raz).
- `runserver` przeładowuje się sam, konsola nie.
- Traceback: patrz, z którego pliku pochodzi błąd.
