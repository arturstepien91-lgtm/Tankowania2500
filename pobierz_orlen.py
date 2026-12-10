import re
import json
from datetime import datetime
from playwright.sync_api import sync_playwright

def wyciagnij_kwote_z_tekstu(tekst):
    # Orlen podaje ceny w formacie "Olej Napędowy Ekodiesel	5 450" (bez groszy) lub z groszami
    for wzorzec in [
        r'Ekodiesel[^0-9\n]{0,40}?(\d[\d\s\xa0]{2,5}(?:[,\.]\d{2})?)',
        r'Olej\s+nap[eę]dowy[^0-9\n]{0,40}?(\d[\d\s\xa0]{2,5}(?:[,\.]\d{2})?)'
    ]:
        match = re.search(wzorzec, tekst, re.I)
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

        try:
            print("--- Otwieram ORLEN ---")
            page.goto('https://www.orlen.pl/pl/dla-biznesu/hurtowe-ceny-paliw', timeout=45000, wait_until='networkidle')
            page.wait_for_timeout(3000)

            for sel in ['#onetrust-accept-btn-handler', 'button:has-text("Zezwól na wszystkie")', 'button:has-text("Akceptuj")']:
                try:
                    if page.locator(sel).first.is_visible(timeout=1500):
                        page.locator(sel).first.click(timeout=2000)
                        page.wait_for_timeout(1500)
                        break
                except Exception:
                    pass

            tekst = page.inner_text('body')
            kwota = wyciagnij_kwote_z_tekstu(tekst)
            if kwota:
                data_match = re.search(r'obowi[aą]zuj[aą]ce\s+od\s+dnia\s+(\d{2}-\d{2}-\d{4})', tekst, re.I)
                data_str = data_match.group(1).replace('-', '.') if data_match else datetime.now().strftime("%d.%m.%Y")
                print(f"Znaleziono na ORLEN: {kwota} PLN/m3 (data: {data_str})")
                browser.close()
                return kwota, 'ORLEN', data_str
            else:
                print("Nie dopasowano w tabeli:", repr(tekst[:800]))
        except Exception as e:
            print(f"Błąd ORLEN: {e}")

        browser.close()
    return None, None, None

netto_1000, zrodlo, data_orlen = szukaj_ceny_playwright()

if netto_1000:
    netto_1l = round(netto_1000 / 1000.0, 4)
    brutto_1l = round(netto_1l * 1.23, 2)
    wynik = {
        "netto_1000": netto_1000,
        "netto_1l": round(netto_1l, 2),
        "brutto_1l": brutto_1l,
        "pelny_zbiornik_2500": round(brutto_1l * 2500, 2),
        "data": data_orlen,
        "zrodlo": zrodlo
    }
    with open("cena.json", "w", encoding="utf-8") as f:
        json.dump(wynik, f, ensure_ascii=False, indent=2)
    print("Zapisano nową cenę:", wynik)
else:
    raise RuntimeError("Nie udało się odczytać ceny ON Ekodiesel!")
