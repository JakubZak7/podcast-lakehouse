## Przegląd
System składa się z trzech usług uruchamianych przez Docker Compose:
- PostgreSQL – dane ustrukturyzowane (podcasty, odcinki, transkrypcje, hurtownia)
- Redis – broker kolejki zadań dla Celery
- RustFS – magazyn obiektów zgodny z S3 (audio, surowe RSS/HTML/JSON)

## PostgreSQL (port 5432)
Po co: dane z relacjami (podcast → odcinki → transkrypcja → segmenty),
zapytania SQL, później hurtownia w osobnym schemacie.
Dlaczego nie pliki/NoSQL: potrzebuję relacji, transakcji i zapytań analitycznych.

## Redis (port 6379)
Po co: kolejka zadań. Producent wrzuca zadanie, worker Celery je zabiera.
Dzięki temu pobieranie i transkrypcja działają równolegle i niezależnie,
a zadanie przerwane awarią nie ginie.
appendonly yes = zapis stanu na dysk, żeby kolejka przetrwała restart.

## RustFS / S3 (API 9000, konsola 9001)
Po co: duże pliki binarne. W bazie trzymam tylko ścieżkę do pliku.
Pojęcia: bucket (główny folder), obiekt (plik), klucz (ścieżka).
S3 to standard – kod nie zależy od konkretnego produktu.

## Docker – pojęcia
- obraz: szablon; kontener: uruchomiony obraz
- wolumen: trwałe dane, przetrwają usunięcie kontenera
- port host:kontener
- w sieci Compose kontenery widzą się po nazwie usługi
- healthcheck: Docker sprawdza, czy usługa naprawdę odpowiada

## Przepływ danych (docelowo)
harmonogram → Redis (zadanie) → worker pobiera RSS → zapis do S3 + metadane do PostgreSQL
→ Redis (zadanie: pobierz audio) → worker → S3
→ Redis (zadanie: transkrybuj) → worker GPU → segmenty do PostgreSQL