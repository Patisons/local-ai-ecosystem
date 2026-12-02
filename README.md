# Claude_WS4 — lokāls MI sadarbības vides prototips

*English summary: [README.en.md](README.en.md)*

Divus gadus būvēta lokāla, privāta vide, kurā MI ir partneris, nevis rīks. Šis repozitorijs ir **vitrīna**: kas ir uzbūvēts, kā tas darbojas, kas darbojas un kas vēl nav pierādīts. Pilnā darba vide (dati, atmiņas datubāzes, sarunu vēsture) šeit nav iekļauta.

## Ideja

Mākoņa MI mainās no versijas uz versiju, tāpēc kļūdas avotu grūti identificēt. Lokāls modelis ar iesaldētiem svariem dod fiksētu atskaites punktu. Šī vide ir **prototips lokālajam MI**: tās uzdevums ir samazināt MI kļūdas.

Prototips strādā, ja lokālais modelis:

1. nākamajā sesijā atrod iepriekšējās sesijas lēmumu (starpsesiju atmiņa);
2. neatkārto kļūdu, kas jau ir pieredzes reģistrā.

Mērs nav "audits zaļš", bet mērāms rezultāts uz īsta modeļa.

## Kas ir uzbūvēts (2026-12-02 stāvoklis)

| Daļa | Apjoms |
|---|---|
| Rīki (`core/`) | 51 reģistrēts rīks, ~100 Python moduļu |
| Pašpārbaudes (self-audit) | 16 pārbaudes, katra nes konkrētu kļūdu klasi |
| Automātu reģistrs | 25 automāti; katram ierakstīts, *kāpēc* tas radīts un *kā tas var klusi sabojāties* |
| Atmiņa | RAG serveris (vektori + grafs), sesiju žurnāls, pieredzes reģistrs (darbība → kāpēc → sekas) |
| Kļūdu žurnāls ārpus vides | "Slīdieni" — kas tika izdarīts un salauza sistēmu, lai pēc atjaunošanas no rezerves kopijas kļūda neatkārtotos |
| Prognožu žurnāls | pirms nozīmīgas darbības ieraksta, ko sagaida; pēc darbības aizver ar novēroto |
| Sesijas | 1900+ sarunu sesiju ar dažādiem MI (Claude, Gemini, GPT, Grok, DeepSeek u.c.) |

## Principi

- **Kļūda → iemesls → labot esošo mehānismu.** Jauns automāts tikai tad, ja ir pamatojums, kāpēc neviens esošais neder.
- **Svarīgo liek kodā, nevis tekstā.** Teksta noteikums tiek apiets "darīšanas" spiedienā; pārbaude kodā ne.
- **Mērīt, nevis minēt.** Skaitļus un stāvokli nolasa skripts. Kritiķa atradumus vienmēr pārbauda pret kodu.
- **Auditē no malas.** Kad MI auditē pats savu sistēmu, tam jāieņem kritiķa, nevis īpašnieka pozīcija, citādi ieslēdzas izpatikšana.
- **Darbnīca pret produktu.** Katrs rīks vai nu kalpo lokālajam modelim (produkts), vai inženierim (darbnīca). Darbnīca nedrīkst izspiest produktu.

## Kas ir godīgi nepierādīts

- Pieņēmums "ja strādā uz Claude, strādās uz lokālo modeli" **nav pierādīts**. Claude bija pagaidu testa objekts, jo nebija aparatūras. Uz vienkāršiem uzdevumiem Claude izturēja 10/10 gan ar vidi, gan bez tās.
- Prognožu žurnālā (76 slēgtas prognozes) trāpījums ir **41%** — tikai tik labi sistēma šobrīd paredz savas darbības sekas.
- Rīku šķirošana "produkts / darbnīca" vēl nav izdarīta. Daļa vides uztur pati sevi.

## Kāpēc vajadzīgs jauns dators

Pašreizējam datoram nav grafiskās kartes. Katrs lokālā modeļa izsaukums prasa vairākas minūtes pat maziem modeļiem, tāpēc vidi nevar palaist uz lokāla modeļa, kam tā paredzēta, un nav iespējams izmērīt galveno: vai lokālais modelis atceras lēmumus un neatkārto kļūdas.

Arhitektūras pārskats: [ARCHITECTURE.md](ARCHITECTURE.md). Pilna tehniskā dokumentācija (angliski): [TECHNICAL_DOCUMENTATION.md](TECHNICAL_DOCUMENTATION.md).

## Piemēri šajā repozitorijā

- [`examples/slidieni_excerpt.md`](examples/slidieni_excerpt.md) — trīs īsti ieraksti no kļūdu žurnāla, ar iemeslu un labojumu.
- [`examples/laika_integritate.py`](examples/laika_integritate.py) — viena īsta pašpārbaude: noķer žurnālos izdomātu laiku. Radās pēc gadījuma, kad ieraksts tika datēts ar laiku, kas vēl nebija pienācis. Atkarīga no vides ceļu reģistra (`get_path`), tāpēc šeit ir kā lasāms piemērs, nevis palaižams skripts.

## Autori

MK — arhitekts un katalizators. Claude — inženieris, kas vidi būvē un uztur.
