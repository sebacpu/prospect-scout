#!/usr/bin/env python3
"""Check the emails in your leads before you send anything.

Usage:
  python verify_emails.py leads.jsonl -o leads.verified.jsonl [--no-dns]

For each address it records in `checks`:
  email ok              syntax fine and the domain has MX (or A) records
  email sin MX          the domain does not receive mail: likely a typo or a dead domain
  email gratuito        gmail/hotmail/yahoo... (fine to send, but it is a signal; see scan_sites)
  email de rol          info@, contacto@, ventas@... : reaches a shared inbox, not a person
  email no coincide     the domain differs from the website domain (check it is the same company)
  email inválido        does not parse

DNS needs `pip install dnspython`. Without it (or with --no-dns) only the offline checks run.
No SMTP probing: it is unreliable and many servers treat it as abuse.
"""
import argparse, os, re, sys

sys.path.insert(0, os.path.dirname(__file__))
from leads import EMAIL_RE, emails, load, save  # noqa: E402
from scan_sites import FREE_MAIL  # noqa: E402

FREE = {d for ds in FREE_MAIL.values() for d in ds}
ROLE = {"info", "contacto", "contact", "contato", "ventas", "vendas", "sales", "admin", "administracion",
        "hola", "hello", "ola", "oi", "comercial", "atencion", "atendimento", "soporte", "suporte", "support",
        "recepcion", "secretaria", "office", "oficina", "mail", "correo", "email", "webmaster", "rrhh"}


def base_domain(host):
    host = re.sub(r"^https?://", "", (host or "").lower()).split("/")[0].removeprefix("www.")
    parts = host.split(".")
    # keep 3 labels for second-level ccTLDs: empresa.com.br, empresa.com.mx, empresa.co.cr
    if len(parts) >= 3 and parts[-2] in ("com", "co", "org", "net", "gob", "gov", "edu", "ac"):
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


_cache = {}


def has_mx(domain):
    """True / False, or None when DNS is unavailable."""
    if domain in _cache:
        return _cache[domain]
    try:
        import dns.resolver  # type: ignore
    except ImportError:
        return None
    ok = None
    for rtype in ("MX", "A"):
        try:
            dns.resolver.resolve(domain, rtype, lifetime=5)
            ok = True
            break
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
            ok = False
        except Exception:
            ok = None
            break
    _cache[domain] = ok
    return ok


def check_email(addr, website="", dns=True):
    out = []
    if not EMAIL_RE.match(addr):
        return ["email inválido"]
    local, dom = addr.lower().rsplit("@", 1)
    if dom in FREE:
        out.append("email gratuito")
    if local.split("+")[0] in ROLE:
        out.append("email de rol")
    if website and dom not in FREE and base_domain(dom) != base_domain(website):
        out.append("email no coincide")
    if dns:
        mx = has_mx(dom)
        if mx is False:
            out.append("email sin MX")
        elif mx and not out:
            out.append("email ok")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("leads", nargs="+")
    ap.add_argument("-o", "--out")
    ap.add_argument("--no-dns", action="store_true")
    a = ap.parse_args()
    dns = not a.no_dns
    if dns and has_mx("example.com") is None:
        print("dnspython not installed or DNS unreachable: running offline checks only", file=sys.stderr)
        dns = False
    leads = load(a.leads)
    bad = 0
    for d in leads:
        notes = []
        for e in emails(d):
            for c in check_email(e, d.get("website", ""), dns):
                notes.append(f"{c}: {e}")
                bad += c in ("email inválido", "email sin MX")
        keep = [c for c in (d.get("checks") or []) if not c.startswith("email")]
        d["checks"] = sorted(set(keep + notes))
        for n in notes:
            if n.startswith(("email inválido", "email sin MX", "email no coincide")):
                print(f"{d['name']}: {n}")
    out = a.out or a.leads[0].replace(".jsonl", ".verified.jsonl")
    save(leads, out)
    print(f"{len(leads)} leads · {bad} addresses to fix · written to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
