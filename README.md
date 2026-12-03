# Site-ul de freebie-uri

Fiecare freebie are pagina lui: omul primește linkul în DM, citește ghidul pe telefon și îl poate descărca ca PDF. Sub ghid stau invitația la webinarul gratuit, abonarea la newsletter și câteva rânduri despre Alex.

Site-ul e static. Se construiește cu un singur script Python, fără dependențe, și se publică singur pe GitHub Pages la fiecare push pe `main`.

## Ce e unde

| Loc | Ce ține |
|---|---|
| `site.json` | Tot ce e comun: Alex, webinarul, newsletterul, adresa site-ului |
| `freebies/<slug>/` | Un freebie: `freebie.json`, `freebie.pdf`, `pagini/`, `og.jpg` |
| `src/` | Stilul, scriptul paginii, fonturile |
| `scripts/adauga_freebie.py` | Face folderul unui freebie nou dintr-un PDF |
| `scripts/build.py` | Construiește site-ul în `dist/` |

## Cum adaugi un freebie

1. Rulează `python3 scripts/adauga_freebie.py <slug> <cale/catre/fisier.pdf>`. Slug-ul devine adresa paginii, de exemplu `reguli-promptul`. Scriptul taie PDF-ul în imagini, scrie textul fiecărei pagini ca descriere a imaginii și lasă un `freebie.json` de completat. Are nevoie de `poppler-utils` și de Pillow.
2. Completează în `freebies/<slug>/freebie.json`:
   - `titlu`: promisiunea de pe copertă. Partea dintre steluțe iese în italic roz: `"2 texte intră. *5 reguli ies.*"`
   - `eticheta`: rândul mic de deasupra, de exemplu `"REGULI · mic ghid"`
   - `promisiune`: un rând despre ce are omul la final
   - `durata`: de exemplu `"2 minute"`
   - `numePdf`: numele cu care se descarcă fișierul
   - `deCopiat` (opțional): un text cu buton de copiat, pus după pagina `dupaPagina`. E pentru prompturi, care se copiază greu dintr-un PDF.
   - `ascuns: true` (opțional): scoate freebie-ul de pe site fără să-l ștergi.
3. Rulează `python3 scripts/build.py` și uită-te la `dist/<slug>/index.html` pe un ecran de telefon.
4. Commit și push pe `main`. Pagina apare la `<adresa site-ului>/<slug>/`.

Pentru un PDF schimbat, rulează din nou pasul 1 cu același slug: imaginile se refac, iar `freebie.json` rămâne.

## Ce se completează în `site.json`

Un text care începe cu `DE COMPLETAT:` e o ciornă. Cât timp `previzualizare` e `true`, ciornele apar pe site, o bandă galbenă de sus spune ce lipsește, iar motoarele de căutare sunt ținute departe. Cu `previzualizare: false`, build-ul se oprește dacă a mai rămas vreo ciornă.

- `adresaSite`: adresa finală, fără `/` la capăt. Din ea se fac imaginile de previzualizare ale linkurilor.
- `creator`: numele, handle-ul, `poza` (un fișier pus în `src/`), `tagline`, `descriere`, `dovezi` (o listă de rânduri scurte, opțională).
- `webinar`: `titlu`, `descriere`, `puncte`, `data`, `durata`, `linkInscriere`. Fără link, butonul duce la newsletter și scrie „Anunță-mă când se deschid înscrierile”. Cu `afisat: false` secțiunea dispare.
- `newsletter`: `actiuneFormular` este adresa la care trimite formularul serviciului de email (orice serviciu dă una pentru formularele HTML), `campEmail` este numele câmpului de email cerut de serviciu, `campuriAscunse` sunt câmpurile fixe cerute de serviciu, iar `campSursa` (opțional) este numele unui câmp în care se trimite slug-ul freebie-ului de pe care s-a abonat omul.
- `legal`: cine răspunde de date și adresa de contact, pentru pagina de confidențialitate.

## Fonturi

Newsreader, sub licența SIL Open Font License 1.1.
