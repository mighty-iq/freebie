# Pentru Claude

Site static pentru freebie-urile lui Alex Uzun. Publicul vine din Instagram, citește pe telefon, în română cu diacritice.

- Când ți se cere „urcă freebie-ul ăsta”, urmează pașii din README, secțiunea „Cum adaugi un freebie”. PDF-urile vin de obicei din `/mnt/project-files/`. Titlul, eticheta și promisiunea se iau de pe coperta PDF-ului, nu se inventează.
- După orice schimbare rulează `python3 scripts/build.py` și privește pagina la 390 px lățime înainte de push.
- Nu inventa date despre Alex, webinar sau newsletter. Ce nu știi rămâne cu `DE COMPLETAT:` în `site.json`.
- `dist/` nu se pune în git. Se construiește la publicare, din `.github/workflows/deploy.yml`.
- Textele din `scripts/build.py` care apar pe site se scriu în română, la persoana a doua singular.
