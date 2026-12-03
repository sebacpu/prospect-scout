#!/usr/bin/env python3
"""Write a personalized subject + email for every lead.

Usage:
  python compose.py business.yaml leads_*.jsonl -o composed.jsonl [--signals signals.yaml]

Language: each lead is written in its `language` field, else the language of its
country (pt for BR), else business.language. Fixed phrases come from assets/locales/<lang>.yaml;
your own texts (intros, values, CTAs, signature) for a second language go under `i18n.<lang>`
in business.yaml.

Rules enforced here:
  * `notes` never reaches an email.
  * Raw signals are softened through signals.yaml; unknown signals stay internal.
  * Summaries are treated as noun phrases (no verb is assumed).
  * Variants are picked by a hash of the company name: no two emails identical, and
    re-running gives the same result.
"""
import argparse, hashlib, json, os, sys
import yaml

sys.path.insert(0, os.path.dirname(__file__))
from leads import load, dedupe, country_language  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")


def h(s):
    return int(hashlib.md5(s.encode("utf-8")).hexdigest(), 16)


def lc(s):
    s = (s or "").strip()
    return s[0].lower() + s[1:] if s and not s[:2].isupper() else s


def nodot(s):
    return (s or "").strip().rstrip(".")


_locales = {}


def locale(lang):
    if lang not in _locales:
        p = os.path.join(ASSETS, "locales", f"{lang}.yaml")
        if not os.path.exists(p):
            raise SystemExit(f"No locale file for '{lang}'. Add assets/locales/{lang}.yaml.")
        _locales[lang] = yaml.safe_load(open(p, encoding="utf-8"))
    return _locales[lang]


def biz_texts(biz, lang):
    """Business texts in `lang`: base business.yaml, overridden by i18n.<lang>."""
    if lang == biz["business"].get("language", "es"):
        return biz
    tr = (biz.get("i18n") or {}).get(lang)
    if not tr:
        raise SystemExit(f"Leads in '{lang}' need an `i18n: {lang}:` block in business.yaml "
                         f"(intros, signature, opt_out and focus/value/ctas per segment).")
    merged = dict(biz)
    for k in ("intros", "opt_out"):
        if k in tr:
            merged[k] = tr[k]
    if "signature" in tr:
        merged["sender"] = dict(biz["sender"], signature=tr["signature"])
    merged["segments"] = {key: dict(seg, **(tr.get("segments", {}).get(key, {})))
                          for key, seg in biz["segments"].items()}
    return merged


def soften(signal, table, lang):
    s = (signal or "").strip().lower()
    for k, v in (table or {}).items():
        if s.startswith(k):
            return v.get("say" if lang == "es" else f"say_{lang}", "")
    return ""


def lead_language(lead, biz):
    return lead.get("language") or country_language(lead.get("country")) or biz["business"].get("language", "es")


def compose(lead, biz, table):
    lang = lead_language(lead, biz)
    L, B = locale(lang), biz_texts(biz, lang)
    seg = B["segments"].get(lead["segment"])
    if seg is None:
        raise SystemExit(f"Unknown segment '{lead['segment']}' for {lead['name']}. Define it in business.yaml.")
    n, k = lead["name"], h(lead["name"])
    intro = B["intros"][k % len(B["intros"])]
    cta = seg["ctas"][(k // 7) % len(seg["ctas"])]
    offer = lc(nodot(lead["offer"]))

    if seg.get("kind") == "startup":
        stage = L["startup_stage"].format(s=lead["stage"].lower()) if lead.get("stage") else ""
        p1 = L["startup_open"].format(n=n, d=lc(nodot(lead["summary"])), s=stage)
        p2 = L["startup_offer"].format(o=offer)
        subject = L["startup_subject"].format(n=n)
    else:
        if lead.get("hook"):
            p1 = L["hook"].format(n=n, h=nodot(lead["hook"]))
        else:
            obs = L["observations"]
            p1 = obs[(k // 3) % len(obs)].format(n=n, d=lc(nodot(lead["summary"])))
        said = "" if lead.get("hook") else soften(lead.get("signal"), table, lang)
        if said:
            p1 += " " + L["signal"].format(x=said)
        p2 = L["offer"].format(o=offer)
        subject = L["subject"].format(n=n, f=seg["focus"])

    body = "\n\n".join([
        L["greeting"].format(n=n),
        f"{intro} {p1}",
        f"{p2} {seg['value']}",
        f"{cta} {B.get('opt_out', '')}".strip(),
        B["sender"]["signature"].strip(),
    ])
    return subject, body, lang


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("business")
    ap.add_argument("leads", nargs="+")
    ap.add_argument("-o", "--out", default="composed.jsonl")
    ap.add_argument("--signals", default=os.path.join(ASSETS, "signals.yaml"))
    a = ap.parse_args()
    biz = yaml.safe_load(open(a.business, encoding="utf-8"))
    table = yaml.safe_load(open(a.signals, encoding="utf-8")) or {}
    leads = dedupe(load(a.leads))
    with open(a.out, "w", encoding="utf-8") as fh:
        for d in leads:
            d["subject"], d["body"], d["language"] = compose(d, biz, table)
            d.pop("_where", None)
            fh.write(json.dumps(d, ensure_ascii=False) + "\n")
    identical = len(leads) - len({d["body"] for d in leads})
    print(f"{len(leads)} emails written to {a.out} ({identical} identical)")


if __name__ == "__main__":
    main()
