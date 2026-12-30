# crunchbrothers.nl

Eén-pagina website voor Crunch Brothers: protein crunch en granola laten maken, gericht op jonge starters met (of op weg naar) een eigen publiek. Roekel en Peti Protein komen er bewust niet in voor; productie loopt onder de certificering van de productiepartner.

## Wat zit erin

```
content/nl.json        Nederlandse teksten (komt op crunchbrothers.nl/)
content/de.json        Duitse teksten (komt op crunchbrothers.nl/de/)
static/                style.css, favicon
build.py               bouwt alles naar public/
.pages.yml             bewerkscherm voor Pages CMS
.github/workflows/     zet de site automatisch online via GitHub Pages
```

## Stijl

Nuchter en boers: akkergroen, hooi en staldeurrood, koppen in een slab-letter (Alfa Slab One) zoals een stempel op een jute zak. Bovenaan een getekende zak op een akker, zonder foto's.

## Duitsland

De Duitse pagina staat op `/de/` met eigen titel en omschrijving voor Google (zoekwoorden als "Protein Crunch herstellen lassen", "Lohnhersteller"). Beide pagina's verwijzen naar elkaar met hreflang, er is een sitemap.xml en robots.txt, en de vragen staan als FAQ-gegevens in de pagina.
Na livegang: meld de site aan bij Google Search Console en stuur de sitemap in. Laat de Duitse tekst één keer nalezen door een Duitstalige.

## Eerst invullen

In `content/nl.json` en `content/de.json` staan placeholders tussen blokhaken:
- `start.minimaal`: minimale afname per smaak (`[aantal]` / `[Anzahl]`)
- `vragen`: klopt het dat jullie in België en Duitsland leveren? En de voettekst "Gemaakt in Nederland"?
- `start.certificering`: welke certificering (`[certificering]`, bijv. IFS of BRCGS)
- `email` en `domein` als die anders worden

Het contactformulier opent nu de mail van de bezoeker. Beter: maak een gratis formulier aan bij Formspree (of een Europees alternatief zoals Formbricks/Basin) en zet de URL in `formulier_actie`.

## Teksten aanpassen

Via https://app.pagescms.org (inloggen met GitHub) → **Teksten Nederlands** of **Teksten Duits**. Opslaan = binnen een minuut live.

## Lokaal bekijken

```
python3 build.py --serve
```
Open http://localhost:8000. Geen extra pakketten nodig.

## Online zetten

Precies zoals bij timoterlouw.nl: repository `crunchbrothers.nl` aanmaken, uploaden (inclusief `.github`), **Settings → Pages → Source: GitHub Actions**, custom domain `crunchbrothers.nl`, DNS A-records 185.199.108.153 t/m .111.153 en CNAME `www` → `gebruikersnaam.github.io`, daarna **Enforce HTTPS**.
