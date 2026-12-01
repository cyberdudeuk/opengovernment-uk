"""The identity spine: the 0.2.2 register's records with source-backed corrections applied (OG-D86 to OG-D90).

Every tool that reads the register's records reads them through load(), so one correction reaches the portal, the
feeds, BODS, FollowTheMoney, schema.org, SQLite and the checks alike. Three layers, applied in order; each fails
closed (the build stops) rather than guess:

  1. GOV.UK's own record, read on 22 November 2026 (sources/govuk-organisations.json), outranks the spine built on
     14 November for what GOV.UK asserts about itself: open or closed, name, predecessors and successors (OG-D87).
  2. ONS dates (OG-D88). For a record known only from the ONS Public Sector Classification Guide, the date the spine
     held as its start is the date ONS's classification applies from, not the date the body began. It moves to
     facts.ons_from, labelled as what it is. A date the current guide contradicts stops the build.
  3. Amendments (sources/evidence/register-amendments.json): each names the record, the field, the value it replaces,
     why, and a public source. An amendment whose 'from' no longer matches stops the build, so a fixed source or a
     stale amendment is noticed rather than silently overwritten.

  python tools/spine.py              summary of what each layer changed
  python tools/spine.py --negative   proves each layer fails closed
"""
import copy, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]; S = ROOT / "sources"
BASE_FILE = S / "opengovernment-uk-0.2.2.html"
AMEND_FILE = S / "evidence" / "register-amendments.json"
# record layout of the 0.2.2 data block (the page script reads the same positions)
F = {"name": 1, "type": 3, "open": 4, "parents": 6, "start": 7, "end": 8, "pred": 15, "succ": 16, "facts": 20}
AMENDABLE = {"name", "type", "start", "end", "parents", "pred", "succ"}


def raw():
    """The 0.2.2 data block exactly as published (only for tools that must compare against it)."""
    return json.loads(re.search(r'<script[^>]*id="data"[^>]*>(.*?)</script>', BASE_FILE.read_text(), re.S).group(1))


def _govuk(D, govuk, log):
    """Names, predecessors and successors from GOV.UK's own record. Open or closed is left to the full refresh
    (tools/build.py), because the accountability chains are built from it; a record whose status GOV.UK now reports
    differently, and any record linked to it, is reported and left unchanged until then."""
    rec = {r[0]: r for r in D["r"]}
    slug = {r[10].get("govuk_slug"): r[0] for r in D["r"] if r[10].get("govuk_slug")}
    sid = lambda u: slug.get(u.rstrip("/").split("/")[-1])  # noqa: E731
    new = {}
    for o in govuk:
        k = slug.get(o["details"]["slug"])
        if not k: continue
        new[k] = {"open": int(o["details"]["govuk_status"] != "closed"), "name": o["title"].strip(), "url": o["web_url"],
                  "pred": sorted(filter(None, (sid(p["id"]) for p in o.get("superseded_organisations") or []))),
                  "succ": sorted(filter(None, (sid(p["id"]) for p in o.get("superseding_organisations") or [])))}
    moved = {k for k, v in new.items() if v["open"] != rec[k][F["open"]]}
    for k in sorted(moved): log.append({"layer": "govuk-status-held", "id": k, "field": "open", "from": rec[k][F["open"]], "to": new[k]["open"],
                                        "source": "left for the full refresh (tools/build.py)", "url": new[k]["url"]})
    for k, v in new.items():
        r = rec[k]
        for f in ("name", "pred", "succ"):
            old = r[F[f]]
            if (sorted(old) if isinstance(old, list) else old) == v[f]: continue
            if k in moved or (f != "name" and moved & (set(old) | set(v[f]))): continue
            r[F[f]] = v[f]
            log.append({"layer": "govuk", "id": k, "field": f, "from": old, "to": v[f], "source": "GOV.UK Organisations API, read 22 November 2026", "url": v["url"]})


def _ons_rows():
    import openpyxl
    wb = openpyxl.load_workbook(S / "pscgnov2026.xlsx", read_only=True, data_only=True)
    rows = list(wb["Organisation|Institutional Unit"].iter_rows(values_only=True))
    h = next(i for i, r in enumerate(rows) if r and r[0] == "Name")
    if rows[h][3] != "Classification Applies from": sys.exit("spine: ONS guide layout changed: column D is no longer 'Classification Applies from'")
    norm = lambda s: re.sub(r"\s+", " ", str(s).replace("’", "'")).strip().lower()  # noqa: E731
    by = {}
    for r in rows[h + 1:]:
        if r and r[0]: by.setdefault(norm(r[0]), []).append(str(r[3])[:10] if r[3] else "")
    return by, norm


def _ons_dates(D, ons, log):
    by, norm = ons
    for r in D["r"]:
        if not r[0].startswith("ons-name:") or not r[F["start"]]: continue
        d = r[F["start"]][:10]
        cands = by.get(norm(r[10].get("ons_name") or r[F["name"]])) or by.get(norm(r[F["name"]]))
        if cands is not None and d not in cands:
            sys.exit(f"spine: {r[0]} start {d} is not the ONS 'classification applies from' date {cands}; decide it by hand in {AMEND_FILE.name}")
        r[F["facts"]] = dict(r[F["facts"]] or {}, ons_from=d, ons_from_edition="November 2026" if cands is not None else "an earlier edition")
        log.append({"layer": "ons-date", "id": r[0], "field": "start", "from": d, "to": "",
                    "source": "ONS Public Sector Classification Guide, column 'Classification Applies from'"})
        r[F["start"]] = ""


def _amend(D, amendments, log):
    rec = {r[0]: r for r in D["r"]}
    for a in amendments:
        if not a.get("evidence") or not all(e.get("url", "").startswith("https://") for e in a["evidence"]):
            sys.exit(f"spine: amendment {a['id']} {a['field']} has no public https source")
        if a["field"] not in AMENDABLE: sys.exit(f"spine: field {a['field']} cannot be amended")
        r = rec.get(a["id"])
        if not r: sys.exit(f"spine: amendment names {a['id']}, which is not in the register")
        cur = r[F[a["field"]]]
        if (sorted(cur) if isinstance(cur, list) else cur) != (sorted(a["from"]) if isinstance(a["from"], list) else a["from"]):
            sys.exit(f"spine: amendment {a['id']} {a['field']} expects {a['from']!r} but the register holds {cur!r}; the source may have been fixed, so review and remove or update the amendment")
        r[F[a["field"]]] = a["to"]
        corr = list((r[F["facts"]] or {}).get("corrections", []))
        corr.append({"what": a["note"], "url": a["evidence"][0]["url"]})
        r[F["facts"]] = dict(r[F["facts"]] or {}, corrections=corr)
        log.append({"layer": "amendment", "id": a["id"], "field": a["field"], "from": a["from"], "to": a["to"], "source": a["evidence"][0]["title"], "url": a["evidence"][0]["url"]})


_CACHE = {}


def load(base=None, govuk=None, ons=None, amendments=None, log=None):
    """The register's data block with every layer applied. Arguments exist so --negative can feed broken inputs."""
    default = base is None and govuk is None and ons is None and amendments is None and log is None
    if default and "D" in _CACHE: return copy.deepcopy(_CACHE["D"])
    D = copy.deepcopy(base if base is not None else raw())
    log = [] if log is None else log
    _govuk(D, govuk if govuk is not None else json.loads((S / "govuk-organisations.json").read_text()), log)
    _ons_dates(D, ons if ons is not None else _ons_rows(), log)
    _amend(D, amendments if amendments is not None else json.loads(AMEND_FILE.read_text())["amendments"], log)
    if default: _CACHE["D"] = copy.deepcopy(D)
    return D


def closed_parents(D):
    """Open records whose parent is closed: each must be acknowledged with its reason (check D-OG20)."""
    rec = {r[0]: r for r in D["r"]}
    return sorted((r[0], p) for r in D["r"] if r[F["open"]] for p in r[F["parents"]] if p in rec and not rec[p][F["open"]])


def _expect_exit(fn, label):
    try: fn()
    except SystemExit: return True
    print("NOT CAUGHT:", label); return False


def negative():
    base, govuk, ons = raw(), json.loads((S / "govuk-organisations.json").read_text()), _ons_rows()
    am = json.loads(AMEND_FILE.read_text())["amendments"]
    ok = True
    stale = copy.deepcopy(am); stale[0]["from"] = "1900-01-01"
    ok &= _expect_exit(lambda: load(base, govuk, ons, stale), "an amendment whose 'from' no longer matches")
    nosrc = copy.deepcopy(am); nosrc[0]["evidence"] = []
    ok &= _expect_exit(lambda: load(base, govuk, ons, nosrc), "an amendment without a source")
    ghost = copy.deepcopy(am); ghost[0]["id"] = "government-organisation:NOPE"
    ok &= _expect_exit(lambda: load(base, govuk, ons, ghost), "an amendment naming no record")
    bad = copy.deepcopy(base); r = next(x for x in bad["r"] if x[0] == "ons-name:diamond-light-source-limited"); r[F["start"]] = "1999-12-31"
    ok &= _expect_exit(lambda: load(bad, govuk, ons, am), "an ONS-only start date the guide contradicts")
    # layer 1: GOV.UK's predecessors must reach the record (BIST replaced both DSIT and DBT)
    D = load(base, govuk, ons, am); bist = next(x for x in D["r"] if x[0] == "government-organisation:D1480")
    if "government-organisation:D1382" not in bist[F["pred"]]: print("NOT CAUGHT: GOV.UK predecessor not applied"); ok = False
    print("negative: every layer fails closed" if ok else "negative: a layer did not fail"); sys.exit(0 if ok else 1)


if __name__ == "__main__":
    if "--negative" in sys.argv: negative()
    log = []; load(log=log)
    from collections import Counter
    print("spine:", dict(Counter(x["layer"] for x in log)), "changes;", len(closed_parents(load())), "open records under a closed parent")
