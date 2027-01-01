#!/usr/bin/env python3
"""Bouwt de Crunch Brothers-site uit content/nl.json en content/de.json naar public/.

  public/index.html      Nederlands
  public/de/index.html   Duits (vindbaar in Duitsland)

Gebruik:
  python3 build.py          bouwen
  python3 build.py --serve  bouwen en bekijken op http://localhost:8000
"""
import html
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "public"
TALEN = {"nl": "/", "de": "/de/"}


def e(s):
    return html.escape(str(s or ""))


def br(s):
    return "<br>".join(e(r) for r in str(s or "").split("\n"))


def zak(stempel):
    """Jute zak met stempel, op een akker. Pure SVG, geen afbeeldingen nodig."""
    regels = [r for r in str(stempel).split("\n") if r.strip()]
    tekst = "".join(
        f'<text x="0" y="{-28 + i * 34}" text-anchor="middle">{e(r)}</text>'
        for i, r in enumerate(regels)
    )
    voren = "".join(
        f'<path d="M{-200 + i * 70} 520 Q 260 {300 + i * 3} {720 - i * 10} 520" />'
        for i in range(12)
    )
    return f"""<svg class="akker" viewBox="0 0 520 520" role="img" aria-label="Jute zak met crunch op een akker">
  <defs>
    <pattern id="jute" width="8" height="8" patternUnits="userSpaceOnUse">
      <rect width="8" height="8" fill="#C9A66B"/>
      <path d="M0 4h8M4 0v8" stroke="#B48F55" stroke-width="1.4"/>
    </pattern>
    <clipPath id="veld"><path d="M0 380 Q 260 300 520 380 V520 H0Z"/></clipPath>
  </defs>
  <path d="M0 380 Q 260 300 520 380 V520 H0Z" fill="#3F6B3A"/>
  <g clip-path="url(#veld)" fill="none" stroke="#E7C86A" stroke-width="5" opacity=".55">{voren}</g>
  <ellipse cx="260" cy="452" rx="150" ry="22" fill="#24331F" opacity=".45"/>
  <g class="zak">
    <path d="M138 140 C 128 250, 120 360, 140 440 Q 260 468 380 440 C 400 360, 392 250, 382 140 Q 260 120 138 140Z" fill="url(#jute)" stroke="#8C6A3A" stroke-width="4"/>
    <path d="M150 140 Q 200 96 232 120 Q 260 84 288 120 Q 322 96 370 140" fill="#D8B77A" stroke="#8C6A3A" stroke-width="4"/>
    <path d="M168 148 Q 260 168 352 148" stroke="#6E4E26" stroke-width="7" fill="none" stroke-linecap="round"/>
    <g transform="translate(260 300) rotate(-6)">
      <rect x="-104" y="-82" width="208" height="150" rx="10" fill="none" stroke="#A8322A" stroke-width="5"/>
      <g class="stempel" fill="#A8322A">{tekst}</g>
    </g>
  </g>
  <g class="halm" stroke="#E7C86A" stroke-width="4" fill="#E7C86A" stroke-linecap="round">
    <path d="M70 470 Q 64 380 84 300" fill="none"/><ellipse cx="86" cy="292" rx="7" ry="13"/><ellipse cx="72" cy="330" rx="6" ry="11" transform="rotate(-30 72 330)"/><ellipse cx="96" cy="336" rx="6" ry="11" transform="rotate(30 96 336)"/>
    <path d="M448 476 Q 456 400 440 330" fill="none"/><ellipse cx="438" cy="322" rx="7" ry="13"/><ellipse cx="426" cy="360" rx="6" ry="11" transform="rotate(-30 426 360)"/><ellipse cx="452" cy="366" rx="6" ry="11" transform="rotate(30 452 366)"/>
  </g>
</svg>"""


def pad_van(t, slug=None):
    basis = TALEN[t]
    return basis + (slug + "/" if slug else "")


def formulier(s):
    f = s["contact"]["velden"]
    actie = s.get("formulier_actie") or f'mailto:{s["email"]}'
    methode = 'method="post"' if s.get("formulier_actie") else 'method="post" enctype="text/plain"'
    keuzes = "".join(
        f'<label class="keuze"><input type="radio" name="verpakking" value="{e(o)}"{" checked" if i == 0 else ""}> {e(o)}</label>'
        for i, o in enumerate(f["zakken_opties"]))
    return f"""<section class="blok smal" id="contact">
  <h2>{e(s["contact"]["kop"])}</h2>
  <p>{e(s["contact"]["tekst"])}</p>
  <form action="{e(actie)}" {methode}>
    <label>{e(f["naam"])}<input name="naam" required autocomplete="name"></label>
    <label>{e(f["email"])}<input name="email" type="email" required autocomplete="email"></label>
    <label>{e(f["idee"])}<textarea name="idee" rows="4" placeholder="{e(f["idee_voorbeeld"])}"></textarea></label>
    <label>{e(f["aantal"])}<input name="aantal" inputmode="numeric"></label>
    <fieldset><legend>{e(f["zakken"])}</legend>{keuzes}</fieldset>
    <button class="knop" type="submit">{e(f["knop"])}</button>
  </form>
  <p class="klein-tekst">{e(f["mail"])} <a href="mailto:{e(s["email"])}">{e(s["email"])}</a></p>
</section>"""


def faq(vragen, kop, id_=None):
    items = "".join(
        f'<details><summary>{e(v["vraag"])}</summary><p>{e(v["antwoord"])}</p></details>' for v in vragen)
    attr = f' id="{id_}"' if id_ else ""
    return f'<section class="blok smal"{attr}>\n  <h2>{e(kop)}</h2>\n  {items}\n</section>'


def faq_ld(vragen):
    return json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": v["vraag"],
                        "acceptedAnswer": {"@type": "Answer", "text": v["antwoord"]}} for v in vragen],
    }, ensure_ascii=False)


def omhulsel(s, alle, pid, titel, omschrijving, inhoud, ld, thuis):
    """Kop, menu en voet om een pagina. pid = product-id of None voor de homepagina."""
    t = s["taal"]
    basis = f'https://{s["domein"]}'

    def pad_in(taal):
        if pid is None:
            return pad_van(taal)
        prod = next(p for p in alle[taal]["producten"] if p["id"] == pid)
        return pad_van(taal, prod["slug"])

    hreflang = "".join(
        f'<link rel="alternate" hreflang="{k}" href="{basis}{pad_in(k)}">' for k in TALEN
    ) + f'<link rel="alternate" hreflang="x-default" href="{basis}{pad_in("nl")}">'
    ander = "de" if t == "nl" else "nl"
    taalknop = f'<a class="taal" href="{pad_in(ander)}" hreflang="{ander}" lang="{ander}">{"Deutsch" if ander == "de" else "Nederlands"}</a>'
    pre = "" if thuis else TALEN[t]
    org_ld = json.dumps({
        "@context": "https://schema.org", "@type": "Organization", "name": s["naam"],
        "url": basis + "/", "email": s["email"], "areaServed": ["NL", "BE", "DE"],
    }, ensure_ascii=False)
    lds = "".join(f'<script type="application/ld+json">{x}</script>' for x in [org_ld] + ld)
    return f"""<!doctype html>
<html lang="{t}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titel)}</title>
<meta name="description" content="{e(omschrijving)}">
<link rel="canonical" href="{basis}{pad_in(t)}">
{hreflang}
<meta property="og:title" content="{e(titel)}">
<meta property="og:description" content="{e(omschrijving)}">
<meta property="og:locale" content="{"nl_NL" if t == "nl" else "de_DE"}">
<link rel="preconnect" href="https://fonts.bunny.net">
<link rel="stylesheet" href="https://fonts.bunny.net/css?family=alfa-slab-one:400|source-sans-3:400,600,700&display=swap">
<link rel="stylesheet" href="/style.css">
<link rel="icon" href="/favicon.svg">
{lds}
</head>
<body>
<header class="top">
  <a class="logo" href="{TALEN[t]}">{e(s["naam"])}</a>
  <nav><a href="{pre}#werkwijze">{e(s["nav"]["werkwijze"])}</a><a href="{pre}#vragen">{e(s["nav"]["vragen"])}</a>{taalknop}<a class="knop klein" href="#contact">{e(s["nav"]["contact"])}</a></nav>
</header>

<main>
{inhoud}
</main>

<footer>
  <p class="voet-logo">{e(s["naam"])}</p>
  <nav class="voet-links">{"".join(f'<a href="{pad_van(t, p["slug"])}">{e(p["kop"])}</a>' for p in s.get("producten", []))}</nav>
  <p>{e(s["voet"])}</p>
  <p><a href="mailto:{e(s["email"])}">{e(s["email"])}</a></p>
</footer>
</body>
</html>
"""


def productkaarten(s, behalve=None):
    t = s["taal"]
    return "".join(
        f'<li><a href="{pad_van(t, p["slug"])}"><h3>{e(p["kop"])}</h3><p>{e(p["kaart"])}</p>'
        f'<span class="meer">{e(s["producten_meer"])}</span></a></li>'
        for p in s.get("producten", []) if p["id"] != behalve)


def homepagina(s, alle):
    def lijst(items):
        return "".join(f'<li><h3>{e(p["titel"])}</h3><p>{e(p["tekst"])}</p></li>' for p in items)

    stappen = "".join(
        f'<li><span class="nr">{i}</span><div><h3>{e(p["titel"])}</h3><p>{e(p["tekst"])}</p></div></li>'
        for i, p in enumerate(s["stappen"]["lijst"], 1))
    producten = ""
    if s.get("producten"):
        producten = f"""<section class="blok">
  <h2>{e(s["producten_kop"])}</h2>
  <ul class="kaarten">{productkaarten(s)}</ul>
</section>"""
    inhoud = f"""<section class="hero">
  <div class="hero-tekst">
    <h1>{br(s["hero"]["kop"])}</h1>
    <p class="lead">{e(s["hero"]["tekst"])}</p>
    <a class="knop" href="#contact">{e(s["hero"]["knop"])}</a>
  </div>
  {zak(s["hero"]["stempel"])}
</section>

<section class="blok">
  <h2>{e(s["voor_wie"]["kop"])}</h2>
  <ul class="drie">{lijst(s["voor_wie"]["punten"])}</ul>
</section>

{producten}

<section class="blok hooi" id="werkwijze">
  <div class="binnen">
    <h2>{e(s["stappen"]["kop"])}</h2>
    <ol class="stappen">{stappen}</ol>
  </div>
</section>

<section class="blok">
  <h2>{e(s["diensten"]["kop"])}</h2>
  <ul class="drie diensten">{lijst(s["diensten"]["lijst"])}</ul>
</section>

<section class="start">
  <div>
    <h2>{e(s["start"]["kop"])}</h2>
    <p>{e(s["start"]["tekst"])}</p>
    <p class="cert">{e(s["start"]["certificering"])}</p>
  </div>
  <p class="minimaal">{e(s["start"]["minimaal"])}</p>
</section>

{faq(s["vragen"], s["vragen_kop"], "vragen")}

{formulier(s)}"""
    return omhulsel(s, alle, None, s["seo"]["titel"], s["seo"]["omschrijving"], inhoud,
                    [faq_ld(s["vragen"])], thuis=True)


def productpagina(s, alle, p):
    t = s["taal"]
    toep = "".join(f"<li>{e(x)}</li>" for x in p["toepassingen"])
    korrels = "".join(f'<li><h3>{e(k["titel"])}</h3><p>{e(k["tekst"])}</p></li>' for k in p["korrels"])
    inhoud = f"""<section class="hero product-hero">
  <div class="hero-tekst">
    <p class="kruimel"><a href="{TALEN[t]}">{e(s["naam"])}</a> / {e(p["kop"])}</p>
    <h1>{e(p["kop"])}</h1>
    <p class="lead">{e(p["intro"])}</p>
    <a class="knop" href="#contact">{e(s["hero"]["knop"])}</a>
  </div>
</section>

<section class="blok">
  <h2>{e(s["toepassing_kop"])}</h2>
  <ul class="vinkjes">{toep}</ul>
</section>

<section class="blok hooi">
  <div class="binnen">
    <h2>{e(s["korrel_kop"])}</h2>
    <ul class="drie diensten">{korrels}</ul>
  </div>
</section>

<section class="start">
  <div>
    <h2>{e(s["start"]["kop"])}</h2>
    <p class="cert">{e(s["start"]["certificering"])}</p>
  </div>
  <p class="minimaal">{e(s["start"]["minimaal"])}</p>
</section>

{faq(p["vragen"], s["product_vragen_kop"])}

<section class="blok">
  <h2>{e(s["andere_producten"])}</h2>
  <ul class="kaarten">{productkaarten(s, behalve=p["id"])}</ul>
</section>

{formulier(s)}"""
    return omhulsel(s, alle, p["id"], p["seo_titel"], p["seo_omschrijving"], inhoud,
                    [faq_ld(p["vragen"])], thuis=False)


def vind(naam, map_):
    """Zoekt een bestand in de submap, of los in de hoofdmap (als de mappen bij het uploaden zijn weggevallen)."""
    for p in (ROOT / map_ / naam, ROOT / naam):
        if p.exists():
            return p
    raise SystemExit(f"Bestand niet gevonden: {map_}/{naam}")


def schrijf(pad, tekst):
    doel = OUT / pad.strip("/") / "index.html"
    doel.parent.mkdir(parents=True, exist_ok=True)
    doel.write_text(tekst, encoding="utf-8")


def build():
    alle = {t: json.loads(vind(f"{t}.json", "content").read_text(encoding="utf-8")) for t in TALEN}
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    if (ROOT / "static").is_dir():
        shutil.copytree(ROOT / "static", OUT, dirs_exist_ok=True)
    else:
        for naam in ("style.css", "favicon.svg"):
            shutil.copy(vind(naam, "static"), OUT / naam)
    paden = []
    for t in TALEN:
        s = alle[t]
        schrijf(pad_van(t), homepagina(s, alle))
        paden.append(pad_van(t))
        for p in s.get("producten", []):
            schrijf(pad_van(t, p["slug"]), productpagina(s, alle, p))
            paden.append(pad_van(t, p["slug"]))
    domein = alle["nl"]["domein"]
    urls = "".join(f"<url><loc>https://{domein}{p}</loc></url>" for p in paden)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
        encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: https://{domein}/sitemap.xml\n", encoding="utf-8")
    (OUT / "CNAME").write_text(domein + "\n", encoding="utf-8")
    print("Gebouwd in", OUT, "-", len(paden), "pagina's")


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import functools
        import http.server
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("Open http://localhost:8000")
        http.server.ThreadingHTTPServer(("", 8000), h).serve_forever()
