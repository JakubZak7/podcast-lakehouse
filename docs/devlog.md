## 2026-12-21
- Wybór tematu: podcasty i audycje + transkrypcja (RTX 4070, termin 15.01).
- Postawiona infrastruktura: PostgreSQL, Redis, magazyn S3 w Docker Compose.
- Problemy:
  - błąd YAML "did not find expected '-' indicator" – brak cudzysłowu
    w linii 44; parser wskazał linię 42 (początek bloku), nie miejsce błędu
  - healthcheck MinIO przez curl nie zadziałałby – nowe obrazy nie mają curl
  - obrazy MinIO zniknęły z rejestrów → przejście na RustFS (ADR 0001)
- Wniosek: przypinanie wersji obrazów + sprawdzanie, czy obraz istnieje,
  zanim zbuduje się na nim architekturę.
