#!/usr/bin/env python3
"""Adaugă un freebie nou pe site, pornind de la PDF-ul lui.

    python3 scripts/adauga_freebie.py <slug> <cale/catre/freebie.pdf>

Face folderul freebies/<slug>/ cu:
  - freebie.pdf        PDF-ul de descărcat
  - pagini/1.webp ...  fiecare pagină ca imagine, pentru citit pe site
  - og.jpg             imaginea care apare când linkul e trimis în DM
  - freebie.json       textele paginii; câmpurile cu „DE COMPLETAT” se scriu de mână

Dacă folderul există deja, înlocuiește PDF-ul și imaginile și păstrează freebie.json
(actualizează doar lista de pagini).

Are nevoie de `pdftoppm` și `pdftotext` (poppler-utils) și de Pillow.
"""
import datetime
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

RADACINA = Path(__file__).resolve().parent.parent
LATIME = 1080  # px; pagina de 540 pt la dublu, destul pentru orice telefon
FUNDAL_OG = (22, 23, 27)


def text_pagina(pdf: Path, nr: int) -> str:
    """Textul unei pagini, pe un rând, pentru atributul alt al imaginii."""
    brut = subprocess.run(
        ["pdftotext", "-f", str(nr), "-l", str(nr), str(pdf), "-"],
        check=True, capture_output=True, text=True,
    ).stdout
    return re.sub(r"\s+", " ", brut).strip()


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    slug, pdf = sys.argv[1], Path(sys.argv[2])
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        sys.exit("Slug-ul are doar litere mici, cifre și cratime, de exemplu: reguli-promptul")
    if slug in ("assets", "confidentialitate"):
        sys.exit(f"„{slug}” este un nume rezervat de site.")
    if not pdf.is_file():
        sys.exit(f"Nu găsesc PDF-ul: {pdf}")

    folder = RADACINA / "freebies" / slug
    pagini = folder / "pagini"
    if pagini.exists():
        shutil.rmtree(pagini)
    pagini.mkdir(parents=True)
    if pdf.resolve() != (folder / "freebie.pdf").resolve():
        shutil.copyfile(pdf, folder / "freebie.pdf")
    pdf = folder / "freebie.pdf"

    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            ["pdftoppm", "-png", "-scale-to-x", str(LATIME), "-scale-to-y", "-1",
             str(pdf), f"{tmp}/p"],
            check=True, stderr=subprocess.DEVNULL,
        )
        png = sorted(Path(tmp).glob("p-*.png"), key=lambda p: int(p.stem.split("-")[-1]))
        if not png:
            sys.exit("PDF-ul nu are nicio pagină.")
        lista = []
        for i, sursa in enumerate(png, start=1):
            img = Image.open(sursa).convert("RGB")
            img.save(pagini / f"{i}.webp", "WEBP", quality=86, method=6)
            lista.append({
                "fisier": f"pagini/{i}.webp",
                "latime": img.width,
                "inaltime": img.height,
                "alt": text_pagina(pdf, i),
            })
            if i == 1:
                # Imaginea de previzualizare a linkului: coperta, centrată pe fundal închis.
                og = Image.new("RGB", (1200, 630), FUNDAL_OG)
                mica = img.resize((round(img.width * 630 / img.height), 630), Image.LANCZOS)
                og.paste(mica, ((1200 - mica.width) // 2, 0))
                og.save(folder / "og.jpg", "JPEG", quality=88)

    fisier_json = folder / "freebie.json"
    if fisier_json.exists():
        date = json.loads(fisier_json.read_text(encoding="utf-8"))
        date["pagini"] = lista
        ce = "actualizat"
    else:
        date = {
            "titlu": "DE COMPLETAT: promisiunea de pe copertă, cu *partea accentuată* între steluțe",
            "eticheta": "DE COMPLETAT: de exemplu REGULI · mic ghid",
            "promisiune": "DE COMPLETAT: un rând despre ce are omul în mână la final",
            "durata": "DE COMPLETAT: de exemplu 2 minute",
            "data": datetime.date.today().isoformat(),
            "numePdf": f"{slug}.pdf",
            "pagini": lista,
        }
        ce = "creat"
    fisier_json.write_text(json.dumps(date, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Am {ce} freebies/{slug}/ cu {len(lista)} pagini.")
    print("Urmează: completează freebie.json, apoi rulează python3 scripts/build.py")


if __name__ == "__main__":
    main()
