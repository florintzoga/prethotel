"""
Monitorizare zilnica a pretului unui sejur pe DirectBooking.ro

Extrage pretul afisat pe pagina de cautare pentru un hotel + perioada fixata
in URL, si il adauga intr-un fisier CSV (data + pret), pentru a putea urmari
evolutia in timp.

Rulare manuala:
    pip install requests beautifulsoup4
    python price_tracker.py

Rulare automata: vezi README.md (cron / Task Scheduler / GitHub Actions)
"""

import csv
import os
import re
from datetime import datetime

import requests
from bs4 import BeautifulSoup

# ---------------------------------------------------------------------------
# CONFIGURARE
# ---------------------------------------------------------------------------

# Link-ul catre cautarea specifica (hotel + perioada + nr persoane fixate).
# Poti schimba acest URL pentru a urmari alt hotel/perioada - important e ca
# datele de check-in (ds=) si numarul de nopti (nrn=) sa ramana fixe, altfel
# nu mai compari acelasi sejur de la o zi la alta.
URL = (
    "https://www.directbooking.ro/search.aspx?"
    "dest=Hurghada&tr=avion&cat=&start=1"
    "&hotel=Rixos%20Premium%20Magawish%20Suites%20Villas%2C%20Hurghada"
    "&nra=2&nrc=1&ds=10/16/2026&nrn=7&vc1=4&vc2=0&vc3=0"
    "&stele=&masa=UAI&pl=cluj&ff=null"
)

CSV_FILE = os.path.join(os.path.dirname(__file__), "prices.csv")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "ro-RO,ro;q=0.9,en;q=0.8",
}

# Pretul apare pe pagina ca "from 4833€" (EN) sau "de la 4833€" (RO)
PRICE_REGEX = re.compile(r"(?:from|de la)\s*([\d.,]+)\s*€", re.IGNORECASE)


def get_price() -> int:
    """Descarca pagina si extrage pretul in EUR ca numar intreg."""
    resp = requests.get(URL, headers=HEADERS, timeout=20)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    text = soup.get_text(" ", strip=True)

    match = PRICE_REGEX.search(text)
    if not match:
        raise ValueError(
            "Nu am gasit pretul in pagina. Structura site-ului s-a schimbat "
            "probabil, sau oferta pentru aceasta perioada nu mai e disponibila."
        )

    price_str = match.group(1).replace(".", "").replace(",", "")
    return int(price_str)


def save_price(price: int) -> None:
    """Adauga o linie noua (data, pret) in CSV. Nu suprascrie datele vechi."""
    file_exists = os.path.isfile(CSV_FILE)

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["date", "price_eur"])
        writer.writerow([datetime.now().strftime("%Y-%m-%d"), price])


if __name__ == "__main__":
    try:
        price = get_price()
        save_price(price)
        print(f"[{datetime.now():%Y-%m-%d %H:%M}] Pret salvat: {price}€")
    except Exception as exc:  # noqa: BLE001
        print(f"Eroare la extragerea pretului: {exc}")
        raise
