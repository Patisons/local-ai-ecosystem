# -*- coding: utf-8 -*-
"""
core/audit_checks/laika_integritate.py -- self_audit parbaude (2026-10-31, todo #205; papildinats #220)

KAPEC: 2026-10-28 manifest_ack_log.jsonl ierakstam bija IZDOMATS laiks '10:40' (ieraksts rakstits pirms 10:24:13);
to noķera tikai parbaude no malas (cita iteracija), nevis kods. Sis modulis nes so klasi kodaa (paskontrole);
parbaude no malas paliek paralela, jo kods ķer tikai paredzeto kļudu klasi.

KO PARBAUDA: katram datetam zurnalam (laika atslega 'datums' vai 'ts'):
  (a) ieraksta laiks nav nakotne pret tagadni (+ SLACK);
  (b) ieraksta laiks neiet atpakal pret iepriekseja DEROSA ieraksta laiku (faila seciba = rakstisanas seciba);
  (c) PEDEJA ieraksta laiks nav velaks par faila pedejas rakstisanas laiku (mtime) + SLACK
      (tikai pedejais, jo mtime = pedejas rakstisanas brizis; aptver tiesi 10:40->10:24 gadijumu).
WARN TIKAI uz ierakstiem ar laiku >= FROM_TS (jauni pec #205); vesture (t.sk. 2026-10-28 10:40->10:24) tiek tikai
SKAITITA detalas. Neparsejami ieraksti tiek skaititi detalas, ne WARN (tiem laika nav).

KASKADE (#220): ieraksts ar problemu (nakotne / atpakal) NEKLUST par atskaites punktu nakamajam ierakstam --
`prev` tiek atjaunots tikai uz ierakstiem bez problemas. Viens izdomats nakotnes ieraksts tapec dod VIENU WARN,
nevis papildus 'atpakal' WARN visam nakamajam ierakstam.

LAIKA JOSLA (#220): ieraksts ar nobidi (piem. ledger '2026-10-25T06:15:37+0200') tiek KONVERTETS uz lokalo laiku
(astimezone().replace(tzinfo=None)) un tikai pec tam salidzinats ar naive now/mtime; ieraksti bez nobides paliek
kaa ir (jau lokali). Python < 3.11 nesaprot '+0200' bez kola -- _parse pievieno kolu.

APTVERTIE FAILI: _notes/*_log.jsonl (automatiski, jauns fails ar sadu nosaukumu tiek aptverts) UN ledger/ledger.jsonl
(hash-ķede, atslega 'ts'; nosaukums neatbilst '*_log.jsonl', tapec iekluts atseviski -- EXTRA_FILES).
NEAPTVER: TU_WS3.md ierakstus ar laiku (nav masinlasama zurnala formata).
ATVERTS: mtime parbaude (c) var dot viltus WARN pec WS atjaunosanas no zip/git (mtime kļust vecaks par pedejo ierakstu);
parbaudit pec nakama restore (todo #220/#221; gaidit dabisko, nebuvet sintetisku). Ja dod viltus WARN: salidzinat tikai ar ierakstu, kura laiks ir PEC restore. WARN 'atpakal pret rindu N' nenosaka, kurs ieraksts ir izdomats -- var but ari pati rinda N; skatit abus.
"""
import json
import pathlib
import re
from datetime import datetime, timedelta

NAME = "laika_integritate"
from get_path import get_path  # (core ir sys.path caur self_audit)
WS_ROOT = pathlib.Path(get_path("WS"))
NOTES = WS_ROOT / "_notes"
EXTRA_FILES = (WS_ROOT / "ledger" / "ledger.jsonl",)  # zurnali ar citu nosaukumu nekaa '*_log.jsonl'
KEYS = ("datums", "ts")
FROM_TS = datetime(2026, 10, 31, 18, 30)  # todo #205 ieviesanas brizis; agrak = vesture
SLACK_MIN = 2  # 'datums' ir ar minutes precizitati; mtime/pulksteņa nobide
SHOW = 6
_TZ_NOCOLON = re.compile(r"([+-]\d{2})(\d{2})$")


def _parse(v):
    """-> naive LOKALAIS datetime vai None. Ar nobidi -> konverte uz lokalo laiku, tad tzinfo nonem."""
    s = str(v).strip()
    try:
        try:
            dt = datetime.fromisoformat(s)
        except ValueError:
            dt = datetime.fromisoformat(_TZ_NOCOLON.sub(r"\1:\2", s))  # '+0200' -> '+02:00' (Python < 3.11)
        if dt.tzinfo is not None:
            dt = dt.astimezone().replace(tzinfo=None)
        return dt
    except Exception:  # noqa
        return None


def _read(path):
    """-> (rows [(rindas_nr, dt)], bad_count). Rindas bez laika atslegas/neparsejamas -> bad."""
    rows, bad = [], 0
    for n, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except Exception:  # noqa
            bad += 1
            continue
        dt = None
        if isinstance(obj, dict):
            for k in KEYS:
                if k in obj:
                    dt = _parse(obj[k])
                    break
        if dt is None:
            bad += 1
        else:
            rows.append((n, dt))
    return rows, bad


def run(now=None, notes_dir=None, from_ts=None, extra_files=None):
    now = now or datetime.now()
    notes = pathlib.Path(notes_dir) if notes_dir else NOTES
    from_ts = from_ts or FROM_TS
    slack = timedelta(minutes=SLACK_MIN)
    if extra_files is None:  # testi ar savu notes_dir nedrikst aizkart dzivo ledger
        extra_files = EXTRA_FILES if notes_dir is None else ()
    new, old, bad_total, n_rows, n_files = [], [], 0, 0, 0
    try:
        files = sorted(notes.glob("*_log.jsonl")) + [pathlib.Path(p) for p in extra_files if pathlib.Path(p).is_file()]
        for f in files:
            rows, bad = _read(f)
            bad_total += bad
            n_rows += len(rows)
            n_files += 1
            mtime = datetime.fromtimestamp(f.stat().st_mtime)
            prev = None
            label = f.name if f.parent == notes else f"{f.parent.name}/{f.name}"
            for i, (n, dt) in enumerate(rows):
                probs = []
                if dt > now + slack:
                    probs.append(f"nakotne ({dt:%Y-%m-%d %H:%M} > tagad {now:%Y-%m-%d %H:%M})")
                if prev is not None and dt < prev[1]:
                    probs.append(f"atpakal pret rindu {prev[0]} ({prev[1]:%Y-%m-%d %H:%M}) -- NENOSAKA, kura no abam ({prev[0]} vai {n}) ir izdomata")
                if i == len(rows) - 1 and dt > mtime + slack:
                    probs.append(f"velak par faila pedejo rakstisanu ({mtime:%Y-%m-%d %H:%M:%S})")
                if probs:
                    ref = max(dt, prev[1]) if prev is not None else dt
                    (new if ref >= from_ts else old).append(f"{label}:{n} {dt:%Y-%m-%d %H:%M} -- " + "; ".join(probs))
                else:
                    prev = (n, dt)  # #220: problemas ieraksts nekluust par atskaites punktu (nav kaskades)
    except Exception as e:  # noqa
        return "FAIL", f"nevar nolasit datetos zurnalus: {e}", []
    tail = f"vesture (pirms {from_ts:%Y-%m-%d %H:%M}, netiek zinota): {len(old)}; neparsejami/bez laika: {bad_total}"
    if not new:
        return "OK", f"{n_files} zurnali, {n_rows} datetie ieraksti, jaunu laika neatbilstibu nav ({tail})", []
    det = new[:SHOW] + ([f"... un vel {len(new) - SHOW}"] if len(new) > SHOW else []) + [tail]
    return "WARN", f"{len(new)} jauni ieraksti ar neticamu laiku (nakotne / atpakal / velak par faila rakstisanu)", det
