# 0001. RustFS zamiast MinIO jako magazyn S3

Data: 2026-12-21
Status: przyjęta

## Kontekst
Plan zakładał MinIO (rekomendowany w treści zadania). Przy `docker compose up`
pobranie obrazu się nie udało: obrazy minio/minio (Docker Hub i quay.io)
nie są już publicznie dostępne – firma wycofała darmowe obrazy.

## Rozważane opcje
1. SeaweedFS 4.50 – uruchomił się, ale konfiguracja uprawnień (IAM)
   nie wczytała się i S3 przyjmował zapytania BEZ klucza. Wymaga dodatkowej
   konfiguracji (security.toml).
2. RustFS 1.0.1 – działa jak MinIO (te same porty, konsola WWW),
   konfiguracja dwiema zmiennymi, poprawnie odrzuca zapytania bez klucza.

## Decyzja
RustFS 1.0.1. Zmienne w .env nazwane neutralnie (S3_*), a kod będzie używał
standardowego API S3 (boto3), żeby wymiana magazynu nie wymagała zmian w kodzie.

## Konsekwencje
+ prosta konfiguracja, konsola do podglądu plików
- młody projekt, mniejsza dojrzałość niż MinIO → ryzyko błędów
- lekcja: zależność od jednego dostawcy może zniknąć z dnia na dzień;
  przypinać wersje i trzymać się standardowych interfejsów