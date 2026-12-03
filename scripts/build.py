#!/usr/bin/env python3
"""Construiește site-ul în dist/ din site.json și din folderele freebies/<slug>/.

    python3 scripts/build.py

Nu are nevoie de nimic în afară de Python 3. Rulează singur la fiecare push pe main
(.github/workflows/deploy.yml), deci de mână se rulează doar pentru verificat local.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

RADACINA = Path(__file__).resolve().parent.parent
DIST = RADACINA / "dist"
SEMN = "DE COMPLETAT"
REZERVATE = {"assets", "confidentialitate"}

lipsuri: list[str] = []  # ce mai e de completat; apare în banda de previzualizare
ciorne: list[str] = []   # texte de probă; cu ele site-ul nu iese din previzualizare


def e(text) -> str:
    return html.escape(str(text), quote=True)


def curat(text: str, ce: str) -> str:
    """Scoate prefixul „DE COMPLETAT:” și ține minte că textul e doar o ciornă."""
    if isinstance(text, str) and text.startswith(SEMN):
        if ce not in lipsuri:
            lipsuri.append(ce)
            ciorne.append(ce)
        return text[len(SEMN):].lstrip(": ").strip()
    return text


def fmt(text: str) -> str:
    """Text cu *accent* între steluțe -> HTML cu <em>."""
    out = re.sub(r"\*(.+?)\*", r"<em>\1</em>", e(text))
    # „AI-ul” și alte cuvinte cu cratimă nu se rup pe două rânduri.
    return re.sub(r"(?<![\w<])(\w+(?:-\w+)+)", r'<span class="nb">\1</span>', out)


def simplu(text: str) -> str:
    """Același text, fără steluțe, pentru <title> și meta."""
    return re.sub(r"\*(.+?)\*", r"\1", text)


def nr_pagini(n: int) -> str:
    return "o pagină" if n == 1 else f"{n} pagini"


# ---------------------------------------------------------------- bucăți comune

def cap(titlu: str, descriere: str, rad: str, site: dict, og: str = "", cale: str = "") -> str:
    adresa = site.get("adresaSite", "").rstrip("/")
    meta = [
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        f"<title>{e(titlu)}</title>",
        f'<meta name="description" content="{e(descriere)}">',
        '<meta name="theme-color" content="#16171b">',
        f'<meta property="og:title" content="{e(titlu)}">',
        f'<meta property="og:description" content="{e(descriere)}">',
        '<meta property="og:type" content="website">',
        '<meta property="og:locale" content="ro_RO">',
    ]
    if site.get("previzualizare"):
        meta.append('<meta name="robots" content="noindex, nofollow">')
    if adresa:
        meta.append(f'<meta property="og:url" content="{e(adresa)}/{e(cale)}">')
        if og:
            meta.append(f'<meta property="og:image" content="{e(adresa)}/{e(og)}">')
            meta.append('<meta property="og:image:width" content="1200">')
            meta.append('<meta property="og:image:height" content="630">')
            meta.append('<meta name="twitter:card" content="summary_large_image">')
    meta += [
        f'<link rel="icon" href="{rad}assets/favicon.svg" type="image/svg+xml">',
        f'<link rel="preload" href="{rad}assets/fonts/newsreader-n-400.woff2" as="font" type="font/woff2" crossorigin>',
        f'<link rel="preload" href="{rad}assets/fonts/newsreader-i-400.woff2" as="font" type="font/woff2" crossorigin>',
        f'<link rel="stylesheet" href="{rad}assets/style.css">',
    ]
    return '<!doctype html>\n<html lang="ro">\n<head>\n' + "\n".join(meta) + "\n</head>\n"


def banda_previzualizare(site: dict) -> str:
    if not site.get("previzualizare"):
        return ""
    return (
        '<details class="previz"><summary><strong>Previzualizare</strong> · textele și ghidurile sunt de probă · '
        "__NR_LIPSURI__ de completat</summary><ul>__LIPSURI__</ul></details>\n"
    )


def bara_sus(site: dict, rad: str, dreapta: str = "") -> str:
    c = site["creator"]
    return f"""<header class="bara">
  <a class="bara-nume" href="{rad}" aria-label="{e(c['nume'])}, toate ghidurile">{e(c['nume'])}</a>
  {dreapta}
  <div class="progres" aria-hidden="true"><span></span></div>
</header>
"""


def sectiune_webinar(site: dict) -> str:
    w = site.get("webinar", {})
    if not w.get("afisat"):
        return ""
    titlu = curat(w.get("titlu", ""), "titlul webinarului")
    descriere = curat(w.get("descriere", ""), "descrierea webinarului")
    puncte = [curat(p, "ce arăți în webinar") for p in w.get("puncte", [])]
    data, durata, link = w.get("data", ""), w.get("durata", ""), w.get("linkInscriere", "")
    if not data:
        lipsuri.append("data webinarului")
    if not link:
        lipsuri.append("linkul de înscriere la webinar")

    cand = e(data) if data else "Data se anunță în curând"
    if durata:
        cand += f" · {e(durata)}"
    if link:
        buton = f'<a class="btn btn-plin" href="{e(link)}" target="_blank" rel="noopener">Rezervă-mi locul gratuit</a>'
        nota = "Gratuit. Primești linkul de intrare pe email."
    else:
        buton = '<a class="btn btn-plin" href="#newsletter">Anunță-mă când se deschid înscrierile</a>'
        nota = "Lasă-ți emailul mai jos și afli primul data."
    lista = "".join(f"<li>{fmt(p)}</li>" for p in puncte)
    return f"""<section class="sectiune webinar" id="webinar" aria-labelledby="webinar-titlu">
  <p class="eticheta">Webinar gratuit · live</p>
  <h2 id="webinar-titlu">{fmt(titlu)}</h2>
  <p class="text">{fmt(descriere)}</p>
  {f'<ul class="bife">{lista}</ul>' if lista else ''}
  <p class="cand">{cand}</p>
  {buton}
  <p class="nota">{nota}</p>
</section>
"""


def sectiune_newsletter(site: dict, rad: str, sursa: str) -> str:
    n = site.get("newsletter", {})
    actiune = n.get("actiuneFormular", "")
    if not actiune:
        lipsuri.append("formularul de newsletter (serviciul de email)")
        if not site.get("previzualizare"):
            return ""
    ascunse = "".join(
        f'<input type="hidden" name="{e(k)}" value="{e(v)}">' for k, v in n.get("campuriAscunse", {}).items()
    )
    if n.get("campSursa"):
        ascunse += f'<input type="hidden" name="{e(n["campSursa"])}" value="{e(sursa)}">'
    return f"""<section class="sectiune newsletter" id="newsletter" aria-labelledby="newsletter-titlu">
  <p class="eticheta">Newsletter</p>
  <h2 id="newsletter-titlu">{fmt(n.get('titlu', ''))}</h2>
  <p class="text">{fmt(n.get('descriere', ''))}</p>
  <form class="formular" method="post" action="{e(actiune)}" data-newsletter>
    <label class="ascuns-vizual" for="camp-email">Adresa ta de email</label>
    <input id="camp-email" type="email" name="{e(n.get('campEmail', 'email'))}" placeholder="adresa ta de email"
           autocomplete="email" inputmode="email" required>
    {ascunse}
    <button class="btn btn-deschis" type="submit">{e(n.get('buton', 'Abonează-mă'))}</button>
  </form>
  <p class="nota" data-mesaj-formular>Prin abonare ești de acord cu <a href="{rad}confidentialitate/">politica de confidențialitate</a>.</p>
</section>
"""


def sectiune_despre(site: dict, rad: str) -> str:
    c = site["creator"]
    descriere = curat(c.get("descriere", ""), "descrierea lui Alex")
    if c.get("poza"):
        poza = f'<img class="poza" src="{rad}assets/{e(c["poza"])}" alt="{e(c["nume"])}" width="96" height="96" loading="lazy">'
    else:
        lipsuri.append("poza lui Alex")
        poza = f'<div class="poza poza-gol" aria-hidden="true">{e(c["nume"][:1])}</div>'
    dovezi = "".join(f"<li>{fmt(d)}</li>" for d in c.get("dovezi", []))
    return f"""<section class="sectiune despre" id="despre" aria-labelledby="despre-titlu">
  <div class="despre-cap">
    {poza}
    <div>
      <p class="eticheta">Cine îți scrie</p>
      <h2 id="despre-titlu">{e(c['nume'])}</h2>
    </div>
  </div>
  <p class="text">{fmt(descriere)}</p>
  {f'<ul class="dovezi">{dovezi}</ul>' if dovezi else ''}
  <a class="btn btn-contur" href="{e(c['instagram'])}" target="_blank" rel="noopener">Scrie-mi pe Instagram · @{e(c['handle'])}</a>
</section>
"""


def carduri(freebies: list[dict], rad: str, fara: str = "") -> str:
    out = []
    for f in freebies:
        if f["slug"] == fara:
            continue
        p = f["pagini"][0]
        out.append(f"""<a class="card" href="{rad}{e(f['slug'])}/">
  <img src="{rad}{e(f['slug'])}/{e(p['fisier'])}" alt="" width="{p['latime']}" height="{p['inaltime']}" loading="lazy">
  <span class="card-text">
    <span class="eticheta">{e(f['eticheta'])}</span>
    <span class="card-titlu">{fmt(f['titlu'])}</span>
    <span class="card-meta">{nr_pagini(len(f['pagini']))} · {e(f['durata'])}</span>
  </span>
</a>""")
    return "\n".join(out)


def subsol(site: dict, rad: str) -> str:
    c = site["creator"]
    return f"""<footer class="subsol">
  <p>© {e(c['nume'])} · <a href="{e(c['instagram'])}" target="_blank" rel="noopener">@{e(c['handle'])}</a></p>
  <p><a href="{rad}">Toate ghidurile</a> · <a href="{rad}confidentialitate/">Confidențialitate</a></p>
</footer>
<script src="{rad}assets/app.js" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- pagini

def pagina_freebie(f: dict, freebies: list[dict], site: dict) -> str:
    rad = "../"
    c = site["creator"]
    slug = f["slug"]
    titlu_simplu = simplu(f["titlu"])
    pdf = e(f["numePdf"])
    descarca_mic = (
        f'<a class="btn btn-mic" href="{pdf}" download data-descarca>'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11m0 0-4.5-4.5M12 15l4.5-4.5M5 20h14"/></svg>'
        "PDF</a>"
    )
    copiat = f.get("deCopiat")
    bucati = []
    for i, p in enumerate(f["pagini"], start=1):
        bucati.append(
            f'<img class="pagina" src="{e(p["fisier"])}" alt="{e(p.get("alt", ""))}" '
            f'width="{p["latime"]}" height="{p["inaltime"]}" '
            f'{"fetchpriority=high" if i == 1 else "loading=lazy"} decoding="async">'
        )
        if copiat and copiat.get("dupaPagina") == i:
            bucati.append(f"""<div class="copiat">
  <p class="eticheta">{e(copiat.get('titlu', 'De copiat'))}</p>
  <pre data-text-copiat>{e(copiat['text'])}</pre>
  <button class="btn btn-deschis" type="button" data-copiaza>{e(copiat.get('buton', 'Copiază'))}</button>
</div>""")
    altele = carduri(freebies, rad, fara=slug)
    return (
        cap(f"{titlu_simplu} · {c['nume']}", f["promisiune"], rad, site, og=f"{slug}/og.jpg", cale=f"{slug}/")
        + '<body class="p-freebie">\n'
        + banda_previzualizare(site)
        + bara_sus(site, rad, descarca_mic)
        + f"""<main>
<section class="intro">
  <p class="eticheta">{e(f['eticheta'])}</p>
  <h1>{fmt(f['titlu'])}</h1>
  <p class="text">{fmt(f['promisiune'])}</p>
  <p class="meta">{nr_pagini(len(f['pagini']))} · {e(f['durata'])} · de la @{e(c['handle'])}</p>
  <div class="butoane">
    <a class="btn btn-deschis" href="#ghid">Citește aici ↓</a>
    <a class="btn btn-contur" href="{pdf}" download data-descarca>Descarcă PDF</a>
  </div>
</section>

<section class="ghid" id="ghid" aria-label="Ghidul, pagină cu pagină" data-ghid>
{chr(10).join(bucati)}
</section>

<section class="sectiune final" aria-labelledby="final-titlu">
  <h2 id="final-titlu">Păstrează-l <em>la îndemână.</em></h2>
  <p class="text">Descarcă ghidul ca PDF sau trimite pagina cuiva care scrie cu AI.</p>
  <a class="btn btn-deschis" href="{pdf}" download data-descarca>Descarcă PDF</a>
  <button class="btn btn-contur" type="button" data-trimite data-titlu="{e(titlu_simplu)}">Trimite-l mai departe</button>
</section>

"""
        + sectiune_webinar(site)
        + sectiune_newsletter(site, rad, slug)
        + sectiune_despre(site, rad)
        + (f"""<section class="sectiune altele" aria-labelledby="altele-titlu">
  <p class="eticheta">Mai departe</p>
  <h2 id="altele-titlu">Alte <em>ghiduri</em></h2>
  <div class="carduri">
{altele}
  </div>
</section>
""" if altele else "")
        + "</main>\n"
        + subsol(site, rad)
    )


def pagina_acasa(freebies: list[dict], site: dict) -> str:
    rad = "./"
    c = site["creator"]
    tagline = curat(c.get("tagline", ""), "rândul de prezentare de pe prima pagină")
    return (
        cap(f"{c['nume']} · ghiduri gratuite", simplu(tagline), rad, site,
            og=f"{freebies[0]['slug']}/og.jpg" if freebies else "")
        + '<body class="p-acasa">\n'
        + banda_previzualizare(site)
        + bara_sus(site, rad, f'<a class="btn btn-mic" href="#webinar">Webinar gratuit</a>' if site.get("webinar", {}).get("afisat") else "")
        + f"""<main>
<section class="intro intro-acasa">
  <p class="eticheta">@{e(c['handle'])} · ghiduri gratuite</p>
  <h1>{fmt(tagline)}</h1>
  <p class="meta">Se citesc pe telefon, în câteva minute. Le poți și descărca.</p>
</section>

<section class="sectiune lista" aria-label="Ghidurile">
  <div class="carduri">
{carduri(freebies, rad)}
  </div>
</section>

"""
        + sectiune_webinar(site)
        + sectiune_newsletter(site, rad, "acasa")
        + sectiune_despre(site, rad)
        + "</main>\n"
        + subsol(site, rad)
    )


def pagina_confidentialitate(site: dict) -> str:
    rad = "../"
    c = site["creator"]
    legal = site.get("legal", {})
    operator = legal.get("operator") or "[numele persoanei sau al firmei care răspunde de date]"
    contact = legal.get("emailContact") or "[adresa de email de contact]"
    if not legal.get("operator") or not legal.get("emailContact"):
        lipsuri.append("datele din politica de confidențialitate")
        ciorne.append("datele din politica de confidențialitate")
    return (
        cap(f"Confidențialitate · {c['nume']}", "Ce date se strâng pe acest site și la ce folosesc.", rad, site,
            cale="confidentialitate/")
        + '<body class="p-text">\n'
        + banda_previzualizare(site)
        + bara_sus(site, rad)
        + f"""<main>
<section class="intro">
  <p class="eticheta">Pe scurt</p>
  <h1>Confidențialitate</h1>
</section>
<section class="sectiune proza">
  <p>Site-ul nu folosește cookie-uri de urmărire și nu cere cont ca să citești sau să descarci un ghid.</p>
  <p>Dacă te abonezi la newsletter, adresa ta de email ajunge la serviciul de email folosit pentru trimitere și e folosită doar ca să primești ghidurile noi și anunțurile despre webinar. Te poți dezabona oricând, din linkul de la finalul fiecărui email.</p>
  <p>Datele sunt în grija: {e(operator)}. Pentru orice întrebare sau ca să ceri ștergerea datelor tale, scrie la {e(contact)}.</p>
</section>
</main>
"""
        + subsol(site, rad)
    )


# ---------------------------------------------------------------- build

def incarca_freebies() -> list[dict]:
    lista = []
    for folder in sorted((RADACINA / "freebies").iterdir()):
        fisier = folder / "freebie.json"
        if not fisier.is_file():
            continue
        f = json.loads(fisier.read_text(encoding="utf-8"))
        if f.get("ascuns"):
            continue
        slug = folder.name
        if slug in REZERVATE:
            sys.exit(f"freebies/{slug}: numele e rezervat de site, alege altul.")
        for camp in ("titlu", "eticheta", "promisiune", "durata", "pagini"):
            if not f.get(camp):
                sys.exit(f"freebies/{slug}/freebie.json: lipsește „{camp}”.")
            if isinstance(f[camp], str):
                f[camp] = curat(f[camp], f"textele ghidului „{slug}”")
        for p in f["pagini"]:
            if not (folder / p["fisier"]).is_file():
                sys.exit(f"freebies/{slug}: lipsește imaginea {p['fisier']}.")
        if not (folder / "freebie.pdf").is_file():
            sys.exit(f"freebies/{slug}: lipsește freebie.pdf.")
        f["slug"] = slug
        f.setdefault("numePdf", f"{slug}.pdf")
        f.setdefault("data", "")
        f["_folder"] = folder
        lista.append(f)
    lista.sort(key=lambda f: f["data"], reverse=True)  # cele mai noi primele
    return lista


def main() -> None:
    site = json.loads((RADACINA / "site.json").read_text(encoding="utf-8"))
    freebies = incarca_freebies()

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(RADACINA / "src", DIST / "assets")

    pagini = {"index.html": pagina_acasa(freebies, site),
              "confidentialitate/index.html": pagina_confidentialitate(site)}
    for f in freebies:
        tinta = DIST / f["slug"]
        shutil.copytree(f["_folder"] / "pagini", tinta / "pagini")
        shutil.copyfile(f["_folder"] / "freebie.pdf", tinta / f["numePdf"])
        if (f["_folder"] / "og.jpg").is_file():
            shutil.copyfile(f["_folder"] / "og.jpg", tinta / "og.jpg")
        pagini[f"{f['slug']}/index.html"] = pagina_freebie(f, freebies, site)

    unice = list(dict.fromkeys(lipsuri))
    for cale, continut in pagini.items():
        fisier = DIST / cale
        fisier.parent.mkdir(parents=True, exist_ok=True)
        continut = continut.replace("__LIPSURI__", "".join(f"<li>{e(l)}</li>" for l in unice))
        continut = continut.replace("__NR_LIPSURI__", str(len(unice)))
        fisier.write_text(continut, encoding="utf-8")
    (DIST / ".nojekyll").write_text("")

    print(f"Gata: {len(freebies)} ghiduri, {len(pagini)} pagini în dist/")
    if unice:
        print("De completat:")
        for l in unice:
            print(f"  - {l}")
    if ciorne and not site.get("previzualizare"):
        sys.exit("Site-ul nu e în previzualizare, dar are încă texte de probă: "
                 + ", ".join(dict.fromkeys(ciorne))
                 + ". Completează-le sau pune „previzualizare”: true în site.json.")


if __name__ == "__main__":
    main()
