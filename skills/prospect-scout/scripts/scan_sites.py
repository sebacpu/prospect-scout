#!/usr/bin/env python3
"""Look at each lead's website and detect visible needs (signals).

Usage:
  python scan_sites.py leads.jsonl -o leads.scanned.jsonl [--timeout 10] [--overwrite]
  python scan_sites.py --html page.html [--url https://example.com]   # test one saved page

What it detects (keys match assets/signals.yaml):
  sitio caído            the site did not load
  sin https              http only, or https fails while http works
  constructor gratuito   free subdomain (wix, webnode, blogspot, wordpress.com, jimdo...)
  plantilla sin completar placeholder text left from a template
  usa gmail / usa hotmail  a free mailbox published as the official contact
  copyright viejo        newest © year is 4+ years old
  no responsive          no <meta name="viewport">
  sitio antiguo          Flash, framesets, <marquee>, <font> tags, old jQuery

The first finding (in the order above) becomes `signal` unless the lead already has one
(use --overwrite to replace). Every finding is listed in `checks`, so you can review it.
Findings are hints, not facts: open the site before you mention one in an email.
"""
import argparse, datetime, json, os, re, ssl, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from leads import load, save  # noqa: E402

UA = "Mozilla/5.0 (compatible; ProspectScout/0.1; +https://github.com/sebacpu/prospect-scout)"
FREE_HOSTS = ("wixsite.com", "webnode.", "blogspot.", "wordpress.com", "jimdofree.com", "jimdosite.com",
              "weebly.com", "site123.me", "godaddysites.com", "negocio.site", "business.site", "mystrikingly.com",
              "squarespace.com", "carrd.co", "google.com/view", "sites.google.com")
FREE_MAIL = {"gmail": ("gmail.com", "googlemail.com"),
             "hotmail": ("hotmail.com", "hotmail.es", "outlook.com", "outlook.es", "live.com", "live.cl", "msn.com"),
             "yahoo": ("yahoo.com", "yahoo.es", "yahoo.com.br", "yahoo.com.mx", "yahoo.com.ar"),
             "bol": ("bol.com.br", "uol.com.br", "terra.com.br", "ig.com.br")}
PLACEHOLDERS = [
    r"lorem ipsum", r"nombre del equipo", r"dise[ñn]o sin t[ií]tulo", r"tu (?:empresa|nombre|t[ií]tulo) aqu[ií]",
    r"t[ií]tulo de la p[aá]gina", r"escribe (?:aqu[ií]|tu)", r"agrega (?:un|tu) (?:t[ií]tulo|texto)",
    r"\+?56\s?9\s?0000\s?0000", r"\b123[- ]?456[- ]?789\b", r"correo@(?:tu)?(?:empresa|dominio)\.",
    r"info@(?:mysite|yoursite|example)\.", r"seu (?:nome|t[ií]tulo) aqui", r"nome da empresa",
    r"just another wordpress site", r"otro sitio de wordpress", r"hello world!|hola,? mundo",
    r"sample page|p[aá]gina de ejemplo", r"your (?:company|title) here", r"edit this text|haz clic para editar",
]
OLD_TECH = [r"<frameset", r"<marquee", r"\.swf[\"']", r"<font\s", r"jquery[-.]1\.[0-7]\.", r"<applet",
            r"<table[^>]+bgcolor", r"ie=edge,chrome=1"]
EMAIL_IN_HTML = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
YEAR_RE = re.compile(r"(?:©|&copy;|copyright)\s*(?:\d{4}\s*[-–]\s*)?((?:19|20)\d{2})", re.I)


def text_only(html):
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    return re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", html))


def analyze(html, url="", now_year=None):
    """Return a list of signal keys found in one page. Pure function (testable offline)."""
    now_year = now_year or datetime.date.today().year
    found = []
    low_url = (url or "").lower()
    if low_url.startswith("http://"):
        found.append("sin https")
    if any(h in low_url for h in FREE_HOSTS):
        found.append("constructor gratuito")
    if not html:
        return found
    low = html.lower()
    txt = text_only(low)
    if any(re.search(p, txt) for p in PLACEHOLDERS):
        found.append("plantilla sin completar")
    domains = {m.group(1).lower() for m in EMAIL_IN_HTML.finditer(low)}
    for kind in ("gmail", "hotmail"):
        if domains & set(FREE_MAIL[kind]):
            found.append(f"usa {kind}")
    years = [int(y) for y in YEAR_RE.findall(low)]
    if years and now_year - max(years) >= 4:
        found.append(f"copyright viejo ({max(years)})")
    if "<html" in low and not re.search(r"<meta[^>]+name=[\"']?viewport", low):
        found.append("no responsive")
    if any(re.search(p, low) for p in OLD_TECH):
        found.append("sitio antiguo")
    return found


ORDER = ["sitio caído", "sin https", "constructor gratuito", "plantilla sin completar", "usa gmail", "usa hotmail",
         "copyright viejo", "no responsive", "sitio antiguo"]


def best(found):
    for k in ORDER:
        for f in found:
            if f.startswith(k):
                return f
    return ""


def fetch(url, timeout):
    """Return (final_url, html) or (url, None) on failure."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "es,pt;q=0.8,en;q=0.5"})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as r:
            raw = r.read(600_000)
            enc = r.headers.get_content_charset() or "utf-8"
            return r.geturl(), raw.decode(enc, "replace")
    except (urllib.error.URLError, ssl.SSLError, TimeoutError, ConnectionError, ValueError, OSError):
        return url, None


def scan_lead(d, timeout):
    web = (d.get("website") or "").strip()
    if not web:
        return ["sin web"] if not (d.get("contact_route") or "").lower().startswith("http") else []
    host = re.sub(r"^https?://", "", web).rstrip("/")
    final, html = fetch("https://" + host, timeout)
    if html is None:
        final, html = fetch("http://" + host, timeout)
        if html is None:
            return ["sitio caído"]
    return analyze(html, final)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("leads", nargs="*")
    ap.add_argument("-o", "--out")
    ap.add_argument("--timeout", type=float, default=10)
    ap.add_argument("--overwrite", action="store_true", help="replace existing `signal` values")
    ap.add_argument("--html", help="analyze one saved HTML file and exit")
    ap.add_argument("--url", default="")
    a = ap.parse_args()
    if a.html:
        print(analyze(open(a.html, encoding="utf-8", errors="replace").read(), a.url) or "no signals")
        return 0
    if not a.leads:
        ap.error("give leads files or --html")
    if fetch("https://example.com", a.timeout)[1] is None and fetch("https://www.wikipedia.org", a.timeout)[1] is None:
        print("No network from this shell (or a proxy blocks it): every site would look down. "
              "Skip scan_sites.py here and keep the signals seen while browsing.", file=sys.stderr)
        return 3
    leads = load(a.leads)
    changed = 0
    for i, d in enumerate(leads, 1):
        found = scan_lead(d, a.timeout)
        d["checks"] = sorted(set((d.get("checks") or []) + [f"web: {f}" for f in found]))
        top = best(found)
        if top and (a.overwrite or not d.get("signal")):
            d["signal"] = top; changed += 1
        print(f"[{i}/{len(leads)}] {d['name']}: {', '.join(found) or 'ok'}", file=sys.stderr)
    out = a.out or a.leads[0].replace(".jsonl", ".scanned.jsonl")
    save(leads, out)
    print(f"{len(leads)} leads scanned · {changed} signals set · written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
