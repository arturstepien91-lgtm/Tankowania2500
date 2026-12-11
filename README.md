# Tankowania2500 v45 PRO

Aplikacja PWA do zarządzania zbiornikiem oleju napędowego (2500 l), flotą pojazdów, tankowaniami, rozliczeniami i historią serwisową.

## Główne cechy v45 PRO

- Offline-first z trwałą kolejką synchronizacji
- Tombstones (znaczniki usunięć) bez automatycznego wygasania
- Pełne kopie zapasowe (w tym zdjęcia, kolejka sync, tombstones)
- Automatyczna aktualizacja hurtowej ceny ON Ekodiesel (Orlen) przez GitHub Actions
- PIN, powiadomienia o niskim poziomie paliwa, OCR, wykresy, eksport CSV/JSON
- Kompatybilność wsteczna z danymi v36+

## Pliki do publikacji

- `index.html`
- `sw.js`
- `manifest.json`
- `cena.json`
- `icon-192.png`
- `icon-512.png`
- `pobierz_orlen.py`
- folder `.github/workflows/orlen.yml`

## Wdrożenie

1. Zrób kopię zapasową JSON z obecnej wersji aplikacji.
2. Wgraj nowe pliki (nadpisz stare).
3. Odśwież aplikację na telefonie.
4. Sprawdź, czy pokazuje **v45 PRO**.
5. Przetestuj dodanie operacji online i offline.

## Bezpieczeństwo

Nie ustawiaj reguł `allow read, write: if true`.  
Szczegóły w pliku `SECURITY.md` oraz przykład reguł w `firestore.rules.example`.
