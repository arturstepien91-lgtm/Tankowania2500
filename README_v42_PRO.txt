TANKOWANIA2500 v42 PRO
=====================

Wersja przygotowana na bazie przesłanego projektu v41.

ZASADA KOMPATYBILNOŚCI
----------------------
- Zachowano dotychczasowy klucz localStorage: zbiornik_on_2500_v36.
- Zachowano kolekcje i dokumenty Firebase używane przez poprzednią wersję.
- Zachowano istniejący format operacji, pojazdów i historii serwisowej.
- Nie wykonano migracji ani czyszczenia danych użytkownika.
- Zmieniono nazwę cache Service Workera, aby urządzenia pobrały pliki v42.

ZMIANY v42 PRO
--------------
1. Synchronizacja i kolejka:
   - pełne wysyłanie nie korzysta już z jednego WriteBatch dla całej historii;
     operacje są wysyłane przez trwałą kolejkę, więc nie przekraczają limitu
     500 zapisów w pojedynczym batchu;
   - kolejka nie jest czyszczona zbiorczo po próbie wysłania;
   - zadanie pozostaje w kolejce, jeśli zapis się nie powiedzie;
   - zapisy i usunięcia są deduplikowane, a usunięcie usuwa oczekujący zapis
     tego samego wpisu;
   - błędne/nieznane zadanie nie jest po cichu kasowane;
   - zapisy mają licznik prób i ostatni komunikat błędu;
   - lokalne ustawienia i serwis nie są nadpisywane snapshotem chmury,
     gdy istnieje oczekująca lokalna zmiana ustawień.
2. Usunięcia:
   - znaczniki usunięcia (tombstones) nie wygasają automatycznie po 7 dniach,
     aby długo nieaktywne urządzenie nie przywróciło skasowanego wpisu.
3. Kopie zapasowe:
   - eksport obejmuje zdjęcia użytkowników, pojazdy, operacje, serwis,
     kolejkę synchronizacji, znaczniki usunięcia i próg alertu paliwa;
   - import zachowuje i scala oczekujące zadania synchronizacji;
   - wynik importu informuje, czy pełna synchronizacja się zakończyła.
4. Bezpieczeństwo:
   - usunięto z instrukcji aplikacji zalecenie publicznego otwierania Firestore
     regułą allow read, write: if true;
   - aplikacja nie zmienia zdalnych reguł Firebase ani nie konfiguruje logowania.
5. Wersja PWA:
   - zmieniono identyfikator cache Service Workera na v42.

WAŻNE OGRANICZENIA / CO SPRAWDZIĆ PO WDROŻENIU
---------------------------------------------
- Nie mam dostępu do Twojego projektu Firebase, więc nie mogłem wykonać
  rzeczywistego testu dwóch telefonów ani sprawdzić reguł po stronie serwera.
- Obecny projekt korzysta z Firestore bez wdrożonego w tej zmianie systemu
  uwierzytelniania. Nie ustawiaj publicznych reguł allow read/write.
  Przed udostępnieniem aplikacji poza zaufaną grupę trzeba wdrożyć Firebase Auth
  oraz reguły ograniczające dostęp do danych.
- Znaczniki usunięcia są przechowywane lokalnie na urządzeniu. Pełna odporność
  na powrót bardzo starego urządzenia wymaga docelowo synchronizowania rejestru
  usunięć po stronie serwera.

TEST PO WDROŻENIU
-----------------
1. Zrób kopię JSON na obecnej wersji przed aktualizacją.
2. Wgraj pliki v42 PRO do repozytorium, nie usuwając konfiguracji workflow.
3. Otwórz aplikację na telefonie i sprawdź, czy pokazuje v42 PRO.
4. Dodaj testową operację online i sprawdź ją na drugim urządzeniu.
5. Wyłącz internet, dodaj testową operację, włącz internet i sprawdź kolejkę.
6. Usuń testową operację offline, przywróć internet i sprawdź, czy nie wróci.
7. Wykonaj eksport JSON, sprawdź czy plik zawiera userPhotos, syncQueue
   i deletedTombstones; następnie przetestuj import na kopii danych.
8. Sprawdź zdjęcia pojazdów/użytkowników, liczniki, serwis, wykresy,
   ceny Orlen, OCR, powiadomienia i pozostałe dotychczasowe funkcje.

Pliki aplikacji do publikacji znajdują się w katalogu głównym archiwum.
