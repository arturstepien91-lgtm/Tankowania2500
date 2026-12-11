# Tankowania2500 v44 PRO

Aplikacja PWA do zarządzania zbiornikiem oleju napędowego (2500 l), flotą pojazdów, tankowaniami, rozliczeniami i historią serwisową.

## Zmiany v44 PRO

- Domyślny użytkownik zapamiętywany osobno na każdym telefonie/przeglądarce.
- Ręczna zmiana osoby przy tankowaniu automatycznie ustawia ją jako domyślną na tym urządzeniu.
- Ostatnio wybrany pojazd/maszyna jest zapamiętywany lokalnie na danym urządzeniu.
- Nowa grafika Snupiego przy dystrybutorze w nagłówku; kliknięcie nadal otwiera Snupeusz Studio.
- Zmieniony identyfikator cache Service Workera, aby PWA pobrała pliki v44.

## Zachowanie ustawień urządzenia

Preferencje domyślnego użytkownika i pojazdu są przechowywane wyłącznie w localStorage danego urządzenia. Nie są wysyłane do Firebase i nie zmieniają ustawień na innych telefonach. Przy pierwszym uruchomieniu domyślnie zaznaczony jest Artur; wybierz właściwą osobę na każdym telefonie jeden raz. Każdy telefon zapamięta swój wybór.

## Pliki do publikacji

Wgraj zawartość archiwum do repozytorium, zachowując istniejące pliki workflow i konfigurację Firebase:

- `index.html`
- `sw.js`
- `manifest.json`
- `snupi-dystrybutor.png`
- pozostałe pliki projektu bez zmian

## Wdrożenie

1. Zrób kopię zapasową JSON z obecnej wersji aplikacji.
2. Wgraj pliki v44 PRO do repozytorium.
3. Otwórz/odśwież aplikację na każdym telefonie.
4. Na każdym telefonie wybierz osobę, która ma być domyślna (np. Tata wybiera Józefa, Artur wybiera Artura).
5. Wybierz domyślny pojazd/maszynę na danym telefonie.
6. Sprawdź, czy aplikacja pokazuje v44 PRO i wykonaj testowy wpis.

## Ważne

Wersja v44 nie zmienia istniejącej historii tankowań, rozliczeń ani schematu danych Firebase. Nie dodaje kont ani logowania.

Nie ustawiaj reguł Firestore `allow read, write: if true`. Szczegóły w `SECURITY.md` i przykład reguł w `firestore.rules.example`.
