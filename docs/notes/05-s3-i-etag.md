# Surowe dane w S3 i pobieranie przyrostowe

## Po co RustFS
- RustFS to magazyn obiektów zgodny z S3, działający lokalnie w Dockerze
  (zamiast MinIO – ADR 0001).
- Baza (PostgreSQL) trzyma dane uporządkowane: tytuły, daty, statusy.
  S3 trzyma pliki: surowy XML, a później audio.
- Duże pliki w bazie spowalniałyby ją i utrudniały kopie zapasowe.
- Bucket = główny folder, key = ścieżka pliku, np. `rss/1/20261222T155728.xml`.
- Używamy `boto3`; ten sam kod zadziała z prawdziwym Amazon S3
  (zmienia się adres i klucze).

## Po co zapisywać surowy XML
- Po poprawce parsera można przetworzyć dane ponownie bez pobierania.
- Feed się zmienia, stare odcinki potrafią z niego znikać – mamy kopię.
- Dowód, co źródło faktycznie zwróciło, przy szukaniu błędów.
- Zapis jest przed parsowaniem, więc błąd parsera nie gubi pliku.
- Warstwa "raw" (bronze): surowe → uporządkowane → analityczne.

## ETag i Last-Modified
- ETag = identyfikator wersji pliku nadany przez serwer.
- Last-Modified = data ostatniej zmiany.
- Przepływ:
  1. pierwsze pobranie: 200 + plik + nagłówki; zapisujemy je przy podcaście
  2. następne: wysyłamy `If-None-Match` i `If-Modified-Since`
  3. bez zmian: 304 bez treści → pomijamy feed
  4. zmiana: 200 + nowy plik → przetwarzamy
- Nagłówki zapisujemy dopiero po udanym przetworzeniu, inaczej błąd
  parsera oznaczałby utratę odcinków.
- Nie każdy serwer to obsługuje – wtedy zawsze dostajemy 200.

## Pomiar (5 feedów, Wi-Fi)
- z pobraniem: 6,7–8,2 s; wszystko 304: 0,9 s

## ETag a idempotencja
- Idempotencja (`update_or_create`): powtórka nie tworzy duplikatów.
- ETag: powtórka w ogóle nie wykonuje zbędnej pracy.

## Ograniczenia
- Po poprawce parsera trzeba czytać z S3 albo wyczyścić ETag.
- Nie mamy jeszcze komendy do ponownego przetwarzania z S3.
- Każde pobranie ze zmianą to nowy plik, więc miejsce rośnie.