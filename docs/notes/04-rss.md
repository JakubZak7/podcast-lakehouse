## Odcinki z RSS
- Feed to plik XML z listą odcinków; audio jest w `enclosure`.
- `requests` pobiera (timeout, kody błędów), `feedparser` czyta XML.
- `parse_feed` normalizuje: czas trwania na sekundy, data w UTC,
  rozmiar jako liczba, brak danych = None.
- Wpisy bez audio pomijamy.
- `fetch_episodes <slug> --limit N` – N to liczba feedów, nie odcinków.
- Idempotencja: `update_or_create(podcast, guid)`.
- try/except wewnątrz pętli: jeden zepsuty feed nie zatrzymuje reszty.

## Słabości (do poprawy)
- feedy pobierane po kolei
- ponowne uruchomienie pobiera wszystko od nowa (brak ETag/Last-Modified)
- jedno zapytanie (lub więcej) do bazy na odcinek
- `description` to surowy HTML
- `FetchRun` nie odróżnia pobrania podcastów od odcinków