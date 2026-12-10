import re
import json
from datetime import datetime
from playwright.sync_api import sync_playwright

def wyciagnij_kwote_z_tekstu(tekst):
    # Szuka liczby obok Ekodiesel (np. 4 850,00 lub 5120.00)
    for wzorzec in [
        r'Ekodiesel[^0-9]{0,80}?(\d[\d\s\xa0]{2,5}[,\.]\d{2})',
        r'Olej\s+nap[eę]dowy[^0-9]{0,80}?(\d[\d\s\xa0]{2,5}[,\.]\d{2})'
    ]:
        match = re.search(wzorzec, tekst, re.S | re.I)
        if match:
            raw = match.group(1).replace(' ', '').replace('\xa0', '').replace(',', '.')
            try:
                kwota = float(raw)
                if 3500 < kwota < 12000:
                    return kwota
            except ValueError:
                pass
    return None

def szukaj_ceny_playwright():
    przechwycone_dane = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            locale='pl-PL',
            timezone_id='Europe/Warsaw'
        )
        page = context.new_page()

        # Nasłuchujemy bezpośrednio na ruch sieciowy (API Orlenu) w tle
        def obsluz_response(response):
            try:
                if 'orlen.pl' in response.url and response.status == 200:
                    ct = response.headers.get('content-type', '')
                    if 'json' in ct or 'api' in response.url.lower() or 'fuel' in response.url.lower():
                        body = response.text()
                        if 'ekodiesel' in body.lower():
                            przechwycone_dane.append(body)
            except Exception:
                pass

        page.on('response', obsluz_response)

        # Próba 1: Oficjalna strona Orlenu (przechwycenie JSON + kliknięcie OneTrust cookies)
        try:
            print("--- Otwieram ORLEN ---")
            page.goto('https://www.orlen.pl/pl/dla-biznesu/hurtowe-ceny-paliw', timeout=45000, wait_until='networkidle')
            page.wait_for_timeout(3000)

            # Klikamy oficjalny przycisk OneTrust na stronie Orlenu
            for sel in ['#onetrust-accept-btn-handler', 'button:has-text("Zezwól na wszystkie")', 'button:has-text("Akceptuj")']:
                try:
                    if page.locator(sel).first.is_visible(timeout=1500):
                        page.locator(sel).first.click(timeout=2000)
                        page.wait_for_timeout(2000)
                        break
                except Exception:
                    pass

            # 1a. Sprawdzamy przechwycone odpowiedzi sieciowe API Orlenu
            for raw_json in przechwycone_dane:
                kwota = wyciagnij_kwote_z_tekstu(raw_json)
                if kwota:
                    print(f"Znaleziono w API Orlenu: {kwota}")
                    browser.close()
                    return kwota, 'ORLEN'

            # 1b. Sprawdzamy wyrenderowany tekst strony po zamknięciu cookies
            tekst = page.inner_text('body')
            kwota = wyciagnij_kwote_z_tekstu(tekst)
            if kwota:
                print(f"Znaleziono na stronie Orlenu: {kwota}")
                browser.close()
                return kwota, 'ORLEN'
            else:
                print("Tekst Orlen po cookies:", tekst[:400]!r)
        except Exception as e:
            print(f"Błąd ORLEN: {e}")

        # Próba 2: Bankier.pl w Chromium (notowania hurtowe PKN Orlen)
        try:
            print("--- Otwieram Bankier.pl ---")
            page.goto('https://www.bankier.pl/gospodarka/wskazniki-makroekonomiczne/ceny-hurtowe-paliw-pkn-orlen', timeout=45000, wait_until='domcontentloaded')
            page.wait_for_timeout(3000)
            tekst = page.inner_text('body')
            kwota = wyciagnij_kwote_z_tekstu(tekst)
            if kwota:
                print(f"Znaleziono na Bankier.pl: {kwota}")
                browser.close()
                return kwota, 'ORLEN (Bankier)'
        except Exception as e:
            print(f"Błąd Bankier: {e}")

        browser.close()
    return None, None

netto_1000, zrodlo = szukaj_ceny_playwright()

if netto_1000:
    netto_1l = round(netto_1000 / 1000.0, 4)
    brutto_1l = round(netto_1l * 1.23, 2)
    wynik = {
        "netto_1000": netto_1000,
        "netto_1l": round(netto_1l, 2),
        "brutto_1l": brutto_1l,
        "pelny_zbiornik_2500": round(brutto_1l * 2500, 2),
        "data": datetime.now().strftime("%d.%m.%Y"),
        "zrodlo": zrodlo
    }
    with open("cena.json", "w", encoding="utf-8") as f:
        json.dump(wynik, f, ensure_ascii=False, indent=2)
    print("Zapisano nową cenę:", wynik)
else:
    raise RuntimeError("Nie udało się odczytać ceny ON Ekodiesel!")
