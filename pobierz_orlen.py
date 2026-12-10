import re
import json
from datetime import datetime
from playwright.sync_api import sync_playwright

def kliknij_cookies(page):
    for tekst_przycisku in ['Akceptuj', 'Zaakceptuj', 'Zgadzam się', 'Accept', 'Rozumiem']:
        try:
            btn = page.get_by_role("button", name=re.compile(tekst_przycisku, re.I)).first
            if btn.is_visible(timeout=1500):
                btn.click(timeout=2000)
                page.wait_for_timeout(1000)
                break
        except Exception:
            pass

def wyciagnij_kwote(tekst, wzorzec):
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
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            locale='pl-PL',
            timezone_id='Europe/Warsaw'
        )
        page = context.new_page()

        zrodla = [
            ('ORLEN', 'https://www.orlen.pl/pl/dla-biznesu/hurtowe-ceny-paliw', r'Ekodiesel.*?(\d[\d\s\xa0]{2,5}[,\.]\d{2})'),
            ('ORLEN (e-petrol)', 'https://www.e-petrol.pl/notowania/rynek-krajowy/ceny-rafinerii', r'ON\s*Ekodiesel.*?(\d[\d\s\xa0]{2,5}[,\.]\d{2})'),
            ('ORLEN (Autocentrum)', 'https://www.autocentrum.pl/paliwa/ceny-paliw/hurtowe/', r'(?:Ekodiesel|Olej nap[eę]dowy).*?(\d[\d\s\xa0]{2,5}[,\.]\d{2})')
        ]

        for nazwa, url, wzorzec in zrodla:
            try:
                print(f"--- Sprawdzam: {nazwa} ({url}) ---")
                page.goto(url, timeout=45000, wait_until='domcontentloaded')
                page.wait_for_timeout(3500)
                kliknij_cookies(page)
                page.wait_for_timeout(2000)
                tekst = page.inner_text('body')
                print(f"Tytuł strony: {page.title()}")
                print(f"Fragment tekstu: {tekst[:400]!r}")
                kwota = wyciagnij_kwote(tekst, wzorzec)
                if kwota:
                    browser.close()
                    return kwota, nazwa
            except Exception as e:
                print(f"Błąd przy {nazwa}: {e}")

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
