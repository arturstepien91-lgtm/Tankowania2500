import urllib.request
import re
import json
from datetime import datetime

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/html, */*;q=0.8',
    'Accept-Language': 'pl-PL,pl;q=0.9,en;q=0.8',
    'Referer': 'https://www.orlen.pl/pl/dla-biznesu/hurtowe-ceny-paliw'
}

def pobierz_raw(url):
    req = urllib.request.Request(url, headers=HEADERS)
    return urllib.request.urlopen(req, timeout=20).read().decode('utf-8', errors='ignore')

def szukaj_ceny_orlen():
    # Próba 1: Oficjalne wewnętrzne API strony Orlenu (JSON)
    api_urls = [
        'https://www.orlen.pl/api/WholesaleFuelPrices/GetWholesaleFuelPrices',
        'https://www.orlen.pl/pl/dla-biznesu/hurtowe-ceny-paliw?handler=WholesaleFuelPrices'
    ]
    for url in api_urls:
        try:
            raw = pobierz_raw(url)
            data = json.loads(raw)
            tekst_json = json.dumps(data, ensure_ascii=False)
            match = re.search(r'Ekodiesel.*?(\d{4}[,\.]\d{2})', tekst_json, re.I)
            if match:
                kwota = float(match.group(1).replace(',', '.'))
                if 3500 < kwota < 12000:
                    return kwota, 'ORLEN (API)'
        except Exception as e:
            print(f"Orlen API ({url}) błąd: {e}")

    # Próba 2: Reflex (oficjalne ceny hurtowe Orlenu)
    try:
        html = pobierz_raw('https://www.reflex.com.pl/ceny-hurtowe-paliw')
        tekst = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html))
        match = re.search(r'(?:Ekodiesel|Olej nap[eę]dowy).*?(\d[\d\s ]{2,5}[,\.]\d{2})', tekst, re.I)
        if match:
            kwota = float(match.group(1).replace(' ', '').replace('\xa0', '').replace(',', '.'))
            if 3500 < kwota < 12000:
                return kwota, 'ORLEN (Reflex)'
    except Exception as e:
        print(f"Reflex błąd: {e}")

    # Próba 3: Bankier.pl / notowania hurtowe
    try:
        html = pobierz_raw('https://www.bankier.pl/gospodarka/wskazniki-makroekonomiczne/ceny-hurtowe-paliw-pkn-orlen')
        tekst = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html))
        match = re.search(r'(?:Ekodiesel|Olej nap[eę]dowy).*?(\d[\d\s ]{2,5}[,\.]\d{2})', tekst, re.I)
        if match:
            kwota = float(match.group(1).replace(' ', '').replace('\xa0', '').replace(',', '.'))
            if 3500 < kwota < 12000:
                return kwota, 'ORLEN (Bankier)'
    except Exception as e:
        print(f"Bankier błąd: {e}")

    return None, None

netto_1000, zrodlo = szukaj_ceny_orlen()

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
    raise RuntimeError("Nie udało się pobrać ceny ON Ekodiesel z żadnego źródła!")
