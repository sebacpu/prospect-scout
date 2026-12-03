#!/usr/bin/env python3
"""Build report.pdf (summary, sending plan, contact index, one card per lead) and report.csv.

Usage:
  python build_report.py business.yaml composed.jsonl -o report
"""
import argparse, csv, json, os, sys
from collections import OrderedDict
from xml.sax.saxutils import escape as E

import yaml
sys.path.insert(0, os.path.dirname(__file__))
from leads import country_name  # noqa: E402
from compose import locale  # noqa: E402
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

INK, GOLD, MUTED = colors.HexColor("#14181F"), colors.HexColor("#B8862B"), colors.HexColor("#5B6270")
LINE, SOFT, LINK = colors.HexColor("#D9DCE1"), colors.HexColor("#F6F3EC"), "#1F4E8C"
PRIO = {"A": 0, "B": 1, "C": 2}


def fonts():
    """Use DejaVu (full accents) when available, fall back to Helvetica."""
    for d in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/dejavu/", "/Library/Fonts/"):
        if os.path.exists(os.path.join(d, "DejaVuSans.ttf")):
            pdfmetrics.registerFont(TTFont("R", d + "DejaVuSans.ttf"))
            pdfmetrics.registerFont(TTFont("B", d + "DejaVuSans-Bold.ttf"))
            return "R", "B"
    return "Helvetica", "Helvetica-Bold"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("business"); ap.add_argument("composed"); ap.add_argument("-o", "--out", default="report")
    a = ap.parse_args()
    biz = yaml.safe_load(open(a.business, encoding="utf-8"))
    leads = [json.loads(l) for l in open(a.composed, encoding="utf-8") if l.strip()]
    segs = biz["segments"]
    T = locale(biz["business"].get("language", "es"))["report"]
    countries = sorted({d.get("country") for d in leads if d.get("country")})
    order = sorted(segs, key=lambda s: segs[s].get("order", 99))
    groups = OrderedDict((s, []) for s in order)
    for d in leads:
        groups.setdefault(d["segment"], []).append(d)
    n = 0
    for s in groups:
        groups[s].sort(key=lambda d: (PRIO.get(d.get("priority"), 3), d["name"].lower()))
        for d in groups[s]:
            n += 1; d["n"] = n

    # CSV for mail-merge
    with open(a.out + ".csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["n", "priority", "segment", "country", "language", "name", "website", "email", "contact_route", "summary",
                    "offer", "source", "signal", "checks", "subject", "body"])
        for s in groups:
            for d in groups[s]:
                w.writerow([d["n"], d.get("priority"), segs.get(s, {}).get("label", s), d.get("country", ""), d.get("language", ""), d["name"], d.get("website", ""),
                            d.get("email", ""), d.get("contact_route", ""), d.get("summary", ""), d.get("offer", ""),
                            d.get("source", ""), d.get("signal", ""), "; ".join(d.get("checks") or []), d["subject"], d["body"]])

    R, B = fonts()
    st = lambda name, **k: ParagraphStyle(name, fontName=k.pop("f", R), textColor=k.pop("c", INK), **k)
    S = dict(h0=st("h0", f=B, fontSize=24, leading=29), sub=st("sub", fontSize=11, leading=15, c=MUTED),
             h1=st("h1", f=B, fontSize=14, leading=18, spaceAfter=6), h2=st("h2", f=B, fontSize=11, leading=14, spaceBefore=8),
             body=st("body", fontSize=9.5, leading=13.5, spaceAfter=4), cell=st("cell", fontSize=7.3, leading=9),
             head=st("head", f=B, fontSize=7.4, leading=9, c=colors.white), name=st("name", f=B, fontSize=10, leading=12.5),
             meta=st("meta", fontSize=7.8, leading=10, c=MUTED), info=st("info", fontSize=8, leading=10.2),
             subj=st("subj", f=B, fontSize=8.2, leading=10.5, c=GOLD), mail=st("mail", fontSize=8, leading=10.6))
    P = lambda t, s="body": Paragraph(t, S[s])
    title = biz["business"].get("report_title", "Prospectos")

    def deco(c, doc):
        c.saveState(); w, h = c._pagesize
        c.setStrokeColor(GOLD); c.line(15*mm, h-11*mm, w-15*mm, h-11*mm)
        c.setFont(R, 7.3); c.setFillColor(MUTED)
        c.drawString(15*mm, h-9*mm, f"{biz['business']['name'].upper()} · {title}")
        c.drawRightString(w-15*mm, 8*mm, str(doc.page)); c.restoreState()

    doc = BaseDocTemplate(a.out + ".pdf", pagesize=A4, title=title, author=biz["business"]["name"])
    pw, ph = A4
    doc.addPageTemplates([PageTemplate(frames=[Frame(16*mm, 15*mm, pw-32*mm, ph-31*mm)], onPage=deco)])
    W = pw - 32*mm
    total, mails = len(leads), sum(bool(d.get("email")) for d in leads)
    tops = sum(d.get("priority") == "A" for d in leads)

    story = [Spacer(1, 12*mm), P(E(biz["business"]["name"]), "sub"), P(f"{total} {T['prospects']}", "h0"),
             Spacer(1, 8*mm)]
    rows = [[P(f"<b>{T['segment']}</b>", "cell"), P(f"<b>{T['prospects'].capitalize()}</b>", "cell"), P(f"<b>{T['with_email']}</b>", "cell"), P(f"<b>{T['priority_a']}</b>", "cell")]]
    for s, ls in groups.items():
        if ls:
            rows.append([P(E(segs.get(s, {}).get("label", s)), "cell"), P(str(len(ls)), "cell"),
                         P(str(sum(bool(d.get("email")) for d in ls)), "cell"), P(str(sum(d.get("priority") == "A" for d in ls)), "cell")])
    rows.append([P(f"<b>{T['total']}</b>", "cell"), P(f"<b>{total}</b>", "cell"), P(f"<b>{mails}</b>", "cell"), P(f"<b>{tops}</b>", "cell")])
    t = Table(rows, colWidths=[100*mm, 25*mm, 25*mm, 25*mm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), .8, INK), ("LINEBELOW", (0, 1), (-1, -2), .25, LINE), ("LINEABOVE", (0, -1), (-1, -1), .8, INK)]))
    story.append(t)
    if len(countries) > 1:
        rows = [[P(f"<b>{T['country']}</b>", "cell"), P(f"<b>{T['prospects'].capitalize()}</b>", "cell"), P(f"<b>{T['with_email']}</b>", "cell"), P(f"<b>{T['priority_a']}</b>", "cell")]]
        for c in sorted(countries, key=lambda c: -sum(d.get("country") == c for d in leads)):
            ls = [d for d in leads if d.get("country") == c]
            rows.append([P(E(country_name(c)), "cell"), P(str(len(ls)), "cell"), P(str(sum(bool(d.get("email")) for d in ls)), "cell"),
                         P(str(sum(d.get("priority") == "A" for d in ls)), "cell")])
        t = Table(rows, colWidths=[100*mm, 25*mm, 25*mm, 25*mm])
        t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), .8, INK), ("LINEBELOW", (0, 1), (-1, -1), .25, LINE)]))
        story += [Spacer(1, 6*mm), t]
    story += [P(T["plan_title"], "h2"), P(T["plan"]), PageBreak(), P(T["index"], "h1")]

    rows = [[P(x, "head") for x in ("#", T["company"], T["segment"], T["country"], T["contact"], "P")]]
    style = [("BACKGROUND", (0, 0), (-1, 0), INK), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 1), (-1, -1), .2, LINE)]
    for s in groups:
        for d in groups[s]:
            rows.append([P(str(d["n"]), "cell"), P("<b>" + E(d["name"]) + "</b>", "cell"), P(E(segs.get(s, {}).get("label", s)), "cell"), P(E(d.get("country", "")), "cell"),
                         P(E(d.get("email") or d.get("contact_route", "")), "cell"), P(d.get("priority", ""), "cell")])
            if d.get("priority") == "A":
                style.append(("BACKGROUND", (0, len(rows)-1), (-1, len(rows)-1), SOFT))
    t = Table(rows, colWidths=[9*mm, 48*mm, 42*mm, 12*mm, 59*mm, 7*mm], repeatRows=1); t.setStyle(TableStyle(style))
    story += [t, PageBreak()]

    def link(web):
        if not web: return ""
        url = web if web.startswith("http") else "https://" + web
        return f' · <link href="{E(url)}" color="{LINK}">{E(web)}</link>'

    for s, ls in groups.items():
        if not ls: continue
        story.append(P(f"{E(segs.get(s, {}).get('label', s))} — {len(ls)}", "h1"))
        for d in ls:
            box = Table([[P(E(d["body"]).replace("\n", "<br/>"), "mail")]], colWidths=[W])
            box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), SOFT if d.get("priority") == "A" else colors.HexColor("#FAFAFA")),
                                     ("BOX", (0, 0), (-1, -1), .3, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                                     ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
            contact = d.get("email") or d.get("contact_route", "")
            story.append(KeepTogether([
                P(f'{d["n"]}. {E(d["name"])}  <font color="#5B6270" size="8">{T["priority"]} {d.get("priority", "")} · {E(country_name(d.get("country")) if d.get("country") else "")}</font>', "name"),
                P(f'<b>{E(contact)}</b>{link(d.get("website", ""))} · {T["source"]}: {E(d.get("source", ""))}', "info"),
                P(f"{T['summary']}: " + E(d.get("summary", "")), "meta"),
                *([P(f"{T['checks']}: " + E("; ".join(d["checks"])), "meta")] if d.get("checks") else []),
                P(f"{T['subject']}: " + E(d["subject"]), "subj"), Spacer(1, 2), box, Spacer(1, 8)]))
        story.append(PageBreak())
    doc.build(story)
    print(f"{a.out}.pdf + {a.out}.csv · {total} leads · {mails} with email · {tops} priority A")


if __name__ == "__main__":
    main()
