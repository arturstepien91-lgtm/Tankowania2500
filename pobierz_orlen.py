import re
import json
from datetime import datetime
from playwright.sync_api import sync_playwright

def szukaj_ceny_playwright():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            locale='pl-PL'
        )
        page = context.new_page()

        # Próba 1: Bezpośrednio oficjalna tabela Orlenu (renderowana w Chromium)
        try:
            page.goto('https://www.orlen.pl/pl/dla-biznesu/hurtowe-ceny-paliw', timeout=45000, wait_until='networkidle')
            page.wait_for_timeout(3000)
            tekst = page.inner_text('body')
            match = re.search(r'Ekodiesel.*?(\d[\d\s\xa0]{2,5}[,\.]\d{2})', tekst, re.S | re.I)
            if match:
                kwota = float(match.group(1).replace(' ', '').replace('\xa0', '').replace(',', '.'))
                if 3500 < kwota < 12000:
                    browser.close()
                    return kwota, 'ORLEN'
        except Exception as e:
            print(f"Orlen Playwright błąd: {e}")

        # Próba 2: e-petrol.pl w prawdziwej przeglądarce
        try:
            page.goto('https://www.e-petrol.pl/notowania/rynek-krajowy/ceny-rafinerii', timeout=45000, wait_until='domcontentloaded')
            page.wait_for_timeout(4000)
            tekst = page.inner_text('body')
            match = re.search(r'ON\s*Ekodiesel.*?(\d[\d\s\xa0]{2,5}[,\.]\d{2})', tekst, re.S | re.I)
            if match:
                kwota = float(match.group(1).replace(' ', '').replace('\xa0', '').replace(',', '.'))
                if 3500 < kwota < 12000:
                    browser.close()
                    return kwota, 'ORLEN (e-petrol)'
        except Exception as e:
            print(f"e-petrol Playwright błąd: {e}")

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
    raise RuntimeError("Nie udało się odczytać ceny ON Ekodiesel w Chromium!")
