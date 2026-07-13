# Monitor pret sejur - DirectBooking.ro

Urmareste zilnic pretul afisat pentru un sejur specific (hotel + perioada
fixata) si il afiseaza intr-un grafic.

## Ce contine

- `price_tracker.py` – extrage pretul curent de pe pagina si il adauga in `prices.csv`
- `prices.csv` – istoricul preturilor (se creeaza automat la prima rulare)
- `index.html` – pagina cu grafic + tabel istoric (foloseste Chart.js)
- `.github/workflows/daily-check.yml` – rulare automata zilnica, gratuit, prin GitHub Actions

## Rulare rapida, locala

```bash
pip install requests beautifulsoup4
python price_tracker.py
```

Dupa 1-2 rulari (pe zile diferite) vei avea date in `prices.csv`. Ca sa
vezi graficul:

```bash
python -m http.server 8000
```

apoi deschide `http://localhost:8000/index.html` in browser.

> Nota: `index.html` trebuie deschis printr-un server local (nu direct din
> Finder/Explorer prin dublu-click), altfel browserul blocheaza citirea
> fisierului `prices.csv` din motive de securitate (CORS).

## Automatizare fara laptop pornit (recomandat) – GitHub Actions

1. Creeaza un repo nou pe GitHub si incarca acest folder (`hotel-price-tracker`) in el.
2. Repo-ul trebuie sa fie ori privat cu Actions activat (implicit activ), ori public.
3. Workflow-ul din `.github/workflows/daily-check.yml` va rula automat in
   fiecare zi la ora 07:00 UTC, va verifica pretul si va face commit in
   `prices.csv` daca s-a schimbat ceva.
4. Poti activa si "GitHub Pages" pentru repo (Settings → Pages → branch
   `main`, root) ca sa ai `index.html` accesibil live la o adresa gen
   `https://<user>.github.io/hotel-price-tracker/`, actualizat automat.

## Automatizare locala alternativa

- **macOS/Linux (cron):**
  ```bash
  crontab -e
  # adauga linia (ruleaza zilnic la 9:00):
  0 9 * * * cd /calea/catre/hotel-price-tracker && /usr/bin/python3 price_tracker.py
  ```
- **Windows (Task Scheduler):** creeaza un task nou, actiune
  `python.exe`, argumente `price_tracker.py`, "Start in" = folderul proiectului,
  trigger zilnic.

## Sa urmaresti alt hotel / alta perioada

Deschide `price_tracker.py` si modifica variabila `URL` cu link-ul complet
de cautare de pe directbooking.ro pentru hotelul/perioada dorita (il obtii
navigand manual pe site si copiind link-ul din bara de adrese dupa ce ai
setat filtrele). Important: pastreaza fixe `ds` (data check-in) si `nrn`
(nr. nopti) intre rulari, altfel nu compari acelasi sejur.

## Limitari de care sa tii cont

- Nu exista API public DirectBooking.ro – scriptul citeste pretul direct
  din pagina HTML. Daca site-ul isi schimba structura, scriptul poate
  incepe sa dea eroare ("Nu am gasit pretul...") si va trebui ajustat
  regex-ul din `price_tracker.py`.
- O rulare pe zi e un volum de trafic nesemnificativ si foarte putin
  probabil sa creeze probleme, dar tot ramane un scraping "neoficial" al
  site-ului – e pentru uz personal, nu pentru redistribuire/comercializare
  a datelor.
- Pretul afisat e "de la X€" – pretul minim pentru acea combinatie de
  filtre (poate varia daca se schimba disponibilitatea camerelor).
