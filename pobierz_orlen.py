#!/usr/bin/env python3
"""
Pobieranie hurtowej ceny ON Ekodiesel z Orlen.
Używane przez GitHub Actions do aktualizacji cena.json.
Wersja ulepszona – więcej fallbacków i lepsza odporność.
"""

import re
import json
import sys
from datetime import datetime

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Brak biblioteki playwright. Zainstaluj: pip install playwright && playwright install chromium")
    sys.exit(1)


def parse_price(raw: str):
    if not raw:
        return None
    cleaned = (
        raw.replace(" ", "")
        .replace("\xa0", "")
        .replace(",", ".")
        .replace("zł", "")
        .strip()
    )
    try:
        value = float(cleaned)
        if 3000 < value < 15000:
            return value
    except ValueError:
        pass
    return None


def extract_price_from_text(text: str):
    patterns = [
        r'Ekodiesel[^0-9\n]{0,60}?(\d[\d\s\xa0]{2,7}(?:[,\.]\d{1,2})?)',
        r'Olej\s+nap[eę]dowy[^0-9\n]{0,60}?(\d[\d\s\xa0]{2,7}(?:[,\.]\d{1,2})?)',
        r'ON\s+Ekodiesel[^0-9\n]{0,40}?(\d[\d\s\xa0]{2,7}(?:[,\.]\d{1,2})?)',
        r'(\d{4,5}(?:[,\.]\d{2})?)\s*(?:PLN|zł)?\s*/\s*m[³3]',
    ]

    price = None
    for pat in patterns:
        match = re.search(pat, text, re.IGNORECASE | re.DOTALL)
        if match:
            price = parse_price(match.group(1))
            if price:
                break

    date_str = None
    date_patterns = [
        r'obowi[aą]zuj[aą]ce\s+od\s+dnia\s+(\d{1,2}[-./]\d{1,2}[-./]\d{4})',
        r'data\s+obowi[aą]zywania[:\s]+(\d{1,2}[-./]\d{1,2}[-./]\d{4})',
        r'(\d{2}[-./]\d{2}[-./]\d{4})',
    ]
    for pat in date_patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            date_str = m.group(1).replace("-", ".").replace("/", ".")
            break

    return price, date_str


def fetch_orlen_price():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
            locale="pl-PL",
            timezone_id="Europe/Warsaw",
            viewport={"width": 1280, "height": 900},
        )
        page = context.new_page()

        try:
            print("--- Otwieram stronę Orlen (hurtowe ceny paliw) ---")
            page.goto(
                "https://www.orlen.pl/pl/dla-biznesu/hurtowe-ceny-paliw",
                timeout=60000,
                wait_until="networkidle",
            )
            page.wait_for_timeout(2500)

            cookie_selectors = [
                "#onetrust-accept-btn-handler",
                'button:has-text("Zezwól na wszystkie")',
                'button:has-text("Akceptuj wszystkie")',
                'button:has-text("Akceptuj")',
                'button:has-text("Accept")',
            ]
            for sel in cookie_selectors:
                try:
                    loc = page.locator(sel).first
                    if loc.is_visible(timeout=1200):
                        loc.click(timeout=2000)
                        page.wait_for_timeout(1200)
                        break
                except Exception:
                    continue

            page.wait_for_timeout(2000)
            text = page.inner_text("body")

            price, date_str = extract_price_from_text(text)

            if price:
                print(f"Znaleziono cenę: {price} PLN/m³ (data: {date_str or 'brak'})")
                browser.close()
                return price, "ORLEN", date_str

            print("Nie udało się dopasować ceny. Fragment tekstu strony:")
            print(repr(text[:1200]))
        except Exception as e:
            print(f"Błąd podczas pobierania: {e}")
        finally:
            try:
                browser.close()
            except Exception:
                pass

    return None, "", None


def main():
    netto_1000, zrodlo, data_orlen = fetch_orlen_price()

    if not netto_1000:
        try:
            with open("cena.json", "r", encoding="utf-8") as f:
                old = json.load(f)
            print("Używam poprzedniej ceny jako fallback (strona niedostępna).")
            print(json.dumps(old, ensure_ascii=False, indent=2))
            sys.exit(0)
        except Exception:
            raise RuntimeError("Nie udało się odczytać ceny ON Ekodiesel i brak lokalnego fallbacku.")

    netto_1l = round(netto_1000 / 1000.0, 4)
    brutto_1l = round(netto_1l * 1.23, 2)
    data_str = data_orlen or datetime.now().strftime("%d.%m.%Y")

    wynik = {
        "netto_1000": netto_1000,
        "netto_1l": round(netto_1l, 2),
        "brutto_1l": brutto_1l,
        "pelny_zbiornik_2500": round(brutto_1l * 2500, 2),
        "data": data_str,
        "zrodlo": zrodlo,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
    }

    with open("cena.json", "w", encoding="utf-8") as f:
        json.dump(wynik, f, ensure_ascii=False, indent=2)

    print("Zapisano nową cenę:")
    print(json.dumps(wynik, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
