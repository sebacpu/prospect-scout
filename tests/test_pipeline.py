#!/usr/bin/env python3
"""Offline tests. Run: python tests/test_pipeline.py  (or pytest)."""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "prospect-scout", "scripts")
ASSETS = os.path.join(ROOT, "skills", "prospect-scout", "assets")
FIX = os.path.join(ROOT, "tests", "fixtures")
sys.path.insert(0, SCRIPTS)

import yaml  # noqa: E402
from scan_sites import analyze, best  # noqa: E402
from verify_emails import check_email, base_domain  # noqa: E402
from compose import compose  # noqa: E402
from leads import check, country_language  # noqa: E402


def page(name):
    return open(os.path.join(FIX, name), encoding="utf-8").read()


def test_scan_old_site():
    f = analyze(page("old_site.html"), "http://transportes.example.cl", now_year=2026)
    for k in ("sin https", "usa gmail", "copyright viejo (2015)", "no responsive", "sitio antiguo"):
        assert k in f, (k, f)
    assert best(f) == "sin https"


def test_scan_template_site():
    f = analyze(page("template_site.html"), "https://x.webnode.cl", now_year=2026)
    assert "plantilla sin completar" in f and "constructor gratuito" in f, f
    assert "no responsive" not in f and not any(x.startswith("copyright") for x in f), f


def test_scan_good_site():
    assert analyze(page("good_site.html"), "https://mineracaoexemplo.com.br", now_year=2026) == []


def test_emails():
    assert check_email("ana@@x.cl", dns=False) == ["email inválido"]
    assert "email gratuito" in check_email("club@gmail.com", dns=False)
    assert "email de rol" in check_email("contato@empresa.com.br", "empresa.com.br", dns=False)
    assert "email no coincide" in check_email("ventas@otra.cl", "https://www.empresa.cl", dns=False)
    assert check_email("juan.perez@empresa.com.mx", "empresa.com.mx", dns=False) == []
    assert base_domain("https://www.loja.com.br/contato") == "loja.com.br"


def test_country_language_and_validation():
    assert country_language("BR") == "pt" and country_language("mx") == "es" and country_language(None) is None
    errors, warnings = check([{"name": "X", "segment": "smb", "source": "s", "summary": "s", "offer": "o",
                               "country": "ZZ", "email": "a@b.cl", "_where": "t:1"}])
    assert not errors and any("unknown country" in w for w in warnings)


def test_compose_languages():
    biz = yaml.safe_load(open(os.path.join(ASSETS, "business.example.yaml"), encoding="utf-8"))
    table = yaml.safe_load(open(os.path.join(ASSETS, "signals.yaml"), encoding="utf-8"))
    base = {"segment": "smb", "summary": "Taller mecánico", "offer": "un sitio con agenda", "signal": "sin https", "source": "t"}
    _, es, lang = compose(dict(base, name="Taller Uno", country="CL"), biz, table)
    assert lang == "es" and es.startswith("Hola, equipo") and "HTTPS" in es
    s, pt, lang = compose(dict(base, name="Oficina Dois", country="BR"), biz, table)
    assert lang == "pt" and pt.startswith("Olá") and "HTTPS" in pt and "Abraços" in pt and "ideia" in s
    _, internal, _ = compose(dict(base, name="Taller Tres", signal="algo raro interno"), biz, table)
    assert "raro" not in internal


def test_end_to_end():
    with tempfile.TemporaryDirectory() as t:
        biz, sample = os.path.join(ASSETS, "business.example.yaml"), os.path.join(ROOT, "examples", "leads.sample.jsonl")
        run = lambda *a: subprocess.run([sys.executable, *a], check=True, capture_output=True, text=True).stdout
        assert "0 errors" in run(os.path.join(SCRIPTS, "leads.py"), "validate", sample)
        run(os.path.join(SCRIPTS, "verify_emails.py"), sample, "-o", f"{t}/v.jsonl", "--no-dns")
        out = run(os.path.join(SCRIPTS, "compose.py"), biz, f"{t}/v.jsonl", "-o", f"{t}/c.jsonl")
        assert "(0 identical)" in out, out
        rows = [json.loads(l) for l in open(f"{t}/c.jsonl", encoding="utf-8")]
        assert {r["language"] for r in rows} == {"es", "pt"}
        run(os.path.join(SCRIPTS, "build_report.py"), biz, f"{t}/c.jsonl", "-o", f"{t}/report")
        assert os.path.getsize(f"{t}/report.pdf") > 5000 and os.path.exists(f"{t}/report.csv")


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in tests:
        fn(); print("ok  ", fn.__name__)
    print(f"{len(tests)} tests passed")
