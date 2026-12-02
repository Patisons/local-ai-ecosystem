# Arhitektūra (īss pārskats, 2026-12-02)

Šis ir īss, no reālā stāvokļa sastādīts pārskats. Pilnā tehniskā dokumentācija vēsturiski ir vairāk nekā 150 KB gara un pēdējo reizi atjaunota pirms vides atdalīšanas (WS3 → WS4), tāpēc tā šeit nav iekļauta.

## Slāņi

1. **Kodols (`core/`)** — ~100 Python moduļu: rīki, atmiņa, audits. Visu orķestrē `run_tool.py`; rīku saraksts tiek savākts no reālā stāvokļa (`ws_map.py`), nevis uzturēts ar roku.
2. **Atmiņa**
   - RAG serveris: vektoru meklēšana + grafs; trīs kolekcijas (identitāte, tehniskais, dati) ChromaDB.
   - SQLite datubāze: sesijas, kļūdas, mērķi, grafa trīskārši.
   - Sesiju žurnāls un pieredzes reģistrs (darbība → kāpēc → sekas → atgriezeniskums).
3. **Saskarne** — šobrīd Claude Desktop + Windows-MCP (boot, rīku izsaukumi, PowerShell). Lokālajam modelim tā jāuzbūvē no jauna: mazs konteksts, CPU, viens klients uz modeļa serveri. Jāšķir kodols no Claude adaptera.
4. **Sargi** — ceļu reģistrs (`All_Path.json`, visi ceļi tikai caur `get_path`), R3 aizsargātie faili (izmaiņa tikai ar žurnāla ierakstu), kļūdu žurnāls ārpus vides, ledger ar ārēju enkuru.

## Sesijas cikls

1. **Boot** — startē RAG, validē ceļus, palaiž self-audit, parāda iepriekšējās sesijas stāvokli un atgādinājumus.
2. **Darbs** — uzdevums vai nākamais atvērtais todo.
3. **Slēgšana** — `session_wrapup`: sesijas žurnāls, RAG ieraksts, git commit.

Boot nav izlaižams pat triviālam jautājumam: pirmā atbildes rinda nes sesijas numuru no boot izvades, un tas ir pārbaudāms. Tas ir piemērs principam "svarīgo liek kodā un pārbaudāmā formā, nevis tikai tekstā".

## Pašpārbaudes

16 self-audit pārbaudes ielādējas automātiski no `core/audit_checks/`. Piemēri: ceļu disciplīna, R3 izmaiņas bez apstiprinājuma, laika integritāte žurnālos, dokumentācijas novirze no koda, MCP žurnāla klusie kļūmju kanāli, prognožu žurnāla ritualizācija. Katrs automāts reģistrā nes trīs lauķus: kāpēc radīts, kā var klusi sabojāties, kas to parāda.

## Deleģēšana

`worker.py` palaiž bezmaksas modeļus (OpenCode) uz failu **kopijām**, ar obligātu `--verify` mērījumu; rezultāts netiek ņemts uz ticības. Atradumus pārbauda pret kodu (apmēram 70% kritiķu atradumu izrādās pareizi).

## Lokālais modelis

Mērķa modelis ir mazs lokāls (piem. Qwen3-8B kvantizēts) ar iesaldētiem svariem. Uz pašreizējās CPU-only aparatūras katrs izsaukums prasa minūtes, tāpēc galvenais mērījums (atmiņa starp sesijām, kļūdu neatkārtošana) vēl nav veikts. Skat. [README](README.md).
