#!/usr/bin/env python3
"""Lead schema, loading, validation, de-duplication and priority scoring.

Usage:
  python leads.py validate leads_*.jsonl
  python leads.py stats leads_*.jsonl
  python leads.py countries            # list supported country codes
"""
import json, re, sys, glob
from collections import Counter

FIELDS = {
    "name": "Company name (required)",
    "segment": "Segment key defined in business.yaml (required)",
    "country": "ISO 3166-1 alpha-2 code: CL, AR, MX, BR... (recommended)",
    "city": "City or region",
    "website": "Domain or URL, only if seen",
    "email": "Published email only. Never guessed.",
    "contact_route": "Form / phone / LinkedIn / profile URL when there is no email",
    "source": "Where the data came from (required)",
    "summary": "Noun phrase: what the company does (required)",
    "signal": "Observed need, raw (internal; softened by compose.py)",
    "offer": "What you would build for THIS company, client-facing (required)",
    "hook": "Optional custom observation: completes 'me llamó la atención que ...'",
    "stage": "Startups only: pre-seed, seed, series A...",
    "language": "Override the email language (es, pt). Default: from country, else business",
    "priority": "A | B | C (computed if empty)",
    "checks": "Written by scan_sites.py / verify_emails.py. Do not edit by hand.",
    "notes": "Internal only. Never used in emails.",
}
REQUIRED = ["name", "segment", "source", "summary", "offer"]
STRONG_SIGNALS = ("sin https", "plantilla sin completar", "error visible", "usa gmail", "usa hotmail",
                  "empresa nueva", "ronda reciente", "sin web", "solo redes", "sitio caído", "constructor gratuito")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+'-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
INTERNAL_WORDS = re.compile(r"\b(ciclo largo|difícil|dificil|vale un correo|licitación|ojo|internal|tu expertise)\b", re.I)

# Latin America + Caribbean. lang = default outreach language.
COUNTRIES = {
    "AR": ("Argentina", "es"), "BO": ("Bolivia", "es"), "BR": ("Brasil", "pt"), "CL": ("Chile", "es"),
    "CO": ("Colombia", "es"), "CR": ("Costa Rica", "es"), "CU": ("Cuba", "es"), "DO": ("República Dominicana", "es"),
    "EC": ("Ecuador", "es"), "GT": ("Guatemala", "es"), "HN": ("Honduras", "es"), "MX": ("México", "es"),
    "NI": ("Nicaragua", "es"), "PA": ("Panamá", "es"), "PE": ("Perú", "es"), "PR": ("Puerto Rico", "es"),
    "PY": ("Paraguay", "es"), "SV": ("El Salvador", "es"), "UY": ("Uruguay", "es"), "VE": ("Venezuela", "es"),
}


def country_language(code):
    return COUNTRIES.get((code or "").upper(), (None, None))[1]


def country_name(code):
    return COUNTRIES.get((code or "").upper(), (code or "—", None))[0]


def key(name):
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def emails(d):
    return [x.strip() for x in re.split(r"[;/,\s]+", d.get("email") or "") if "@" in x]


def load(paths):
    files = []
    for p in paths:
        files.extend(sorted(glob.glob(p)) or [p])
    leads = []
    for f in files:
        with open(f, encoding="utf-8") as fh:
            for i, line in enumerate(fh, 1):
                line = line.strip()
                if not line or line.startswith("//"):
                    continue
                try:
                    d = json.loads(line)
                except json.JSONDecodeError as e:
                    raise SystemExit(f"{f}:{i}: invalid JSON ({e})")
                d["_where"] = f"{f}:{i}"
                leads.append(d)
    return leads


def save(leads, path):
    with open(path, "w", encoding="utf-8") as fh:
        for d in leads:
            d = {k: v for k, v in d.items() if not k.startswith("_")}
            fh.write(json.dumps(d, ensure_ascii=False) + "\n")


def score(d):
    if d.get("priority") in ("A", "B", "C"):
        return d["priority"]
    sig = (d.get("signal") or "").lower()
    if any(sig.startswith(s) for s in STRONG_SIGNALS):
        return "A"
    if (d.get("stage") or "").lower().startswith(("pre", "seed", "semilla")):
        return "B"
    return "B" if d.get("email") else "C"


def check(leads):
    errors, warnings = [], []
    seen = {}
    for d in leads:
        w = d.get("_where", "?")
        for f in REQUIRED:
            if not str(d.get(f, "")).strip():
                errors.append(f"{w}: missing '{f}'")
        for part in emails(d):
            if not EMAIL_RE.match(part):
                errors.append(f"{w}: email does not look valid: {part!r}")
        if not emails(d) and not (d.get("contact_route") or "").strip():
            warnings.append(f"{w}: no email and no contact_route ({d.get('name')})")
        c = d.get("country")
        if c and c.upper() not in COUNTRIES:
            warnings.append(f"{w}: unknown country code {c!r} (see `leads.py countries`)")
        for f in ("offer", "hook", "summary"):
            if INTERNAL_WORDS.search(d.get(f) or ""):
                warnings.append(f"{w}: '{f}' contains internal-sounding words; move them to 'notes'")
        k = key(d.get("name"))
        if k in seen:
            warnings.append(f"{w}: duplicate of {seen[k]} ({d.get('name')})")
        else:
            seen[k] = w
    return errors, warnings


def dedupe(leads):
    out, seen = [], set()
    for d in leads:
        k = key(d.get("name"))
        if k and k not in seen:
            seen.add(k)
            d["priority"] = score(d)
            out.append(d)
    return out


def main(argv):
    if len(argv) >= 2 and argv[1] == "countries":
        for c, (n, l) in sorted(COUNTRIES.items()):
            print(f"{c}  {n} ({l})")
        return 0
    if len(argv) < 3 or argv[1] not in ("validate", "stats"):
        print(__doc__); return 2
    leads = load(argv[2:])
    if argv[1] == "validate":
        errors, warnings = check(leads)
        for m in errors: print("ERROR  ", m)
        for m in warnings: print("WARN   ", m)
        print(f"\n{len(leads)} leads · {len(errors)} errors · {len(warnings)} warnings")
        return 1 if errors else 0
    u = dedupe(leads)
    print(f"{len(u)} unique leads · {sum(bool(emails(d)) for d in u)} with email")
    print("by segment:")
    for seg, n in Counter(d["segment"] for d in u).most_common():
        print(f"  {n:4d}  {seg}")
    print("by country:")
    for c, n in Counter(country_name(d.get("country")) for d in u).most_common():
        print(f"  {n:4d}  {c}")
    print("priority:", dict(Counter(d["priority"] for d in u)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
