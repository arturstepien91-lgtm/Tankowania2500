import urllib.request
import re
import json
from datetime import datetime

def pobierz_html(url):
    req = urllib.request.Request(
        url,
        headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Accept-Language': 'pl-PL,pl;q=0.9,en;q=0.8'
        }
    )
    return urllib.request.urlopen(req, timeout=20).read().decode('utf-8', errors='ignore')

def szukaj_ceny_orlen():
    # Próba 1: Bezpośrednio ze strony hurtowej Orlenu
    try:
        html = pobierz_html('https://www.orlen.pl/pl/dla-biznesu/hurtowe-ceny-paliw')
        match = re.search(r'Ekodiesel.*?(\d[\d\s\xa0]{2,6}[,\.]\d{2})', html, re.S | re.I)
        if match:
            kwota = float(match.group(1).replace(' ', '').replace('\xa0', '').replace(',', '.'))
            if 3000 < kwota < 15000:
                return kwota, 'ORLEN'
    except Exception as e:
        print(f"Orlen bezpośrednio nie odpowiedział: {e}")

    # Próba 2 (zapasowa): Oficjalne notowanie hurtowe Orlenu na e-petrol.pl
    try:
        html = pobierz_html('https://www.e-petrol.pl/notowania/rynek-krajowy/ceny-rafinerii')
        match = re.search(r'ON\s*Ekodiesel.*?(\d[\d\s\xa0]{2,6}[,\.]\d{2})', html, re.S | re.I)
        if match:
            kwota = float(match.group(1).replace(' ', '').replace('\xa0', '').replace(',', '.'))
            if 3000 < kwota < 15000:
                return kwota, 'ORLEN (e-petrol)'
    except Exception as e:
        print(f"Zapasowe źródło też nie odpowiedziało: {e}")

    return None, None

netto_1000, zrodlo = szukaj_ceny_orlen()

if netto_1000:
    brutto_1l = round((netto_1000 / 1000.0) * 1.23, 2)
    netto_1l = round(netto_1000 / 1000.0, 2)
    wynik = {
        "netto_1000": netto_1000,
        "netto_1l": netto_1l,
        "brutto_1l": brutto_1l,
        "pelny_zbiornik_2500": round(brutto_1l * 2500, 2),
        "data": datetime.now().strftime("%d.%m.%Y"),
        "zrodlo": zrodlo
    }
    with open("cena.json", "w", encoding="utf-8") as f:
        json.dump(wynik, f, ensure_ascii=False, indent=2)
    print("Zapisano nową cenę:", wynik)
else:
    print("Nie udało się pobrać ceny — zachowuję dotychczasowy plik cena.json.")
