---
name: prospect-scout
description: Build a B2B prospect list for a business or startup — research companies by segment, capture verified contacts and buying signals, write a personalized cold email per company, and deliver a PDF + CSV. Use when someone asks to find clients, leads or prospects, or to "revive" a business with outreach.
---

# Prospect Scout

Turn a short description of a business into a list of real companies that could buy from it. Each company gets a verified contact, a one-line summary, the signal that shows a need, a specific offer and a personalized email. Deliver `report.pdf` (to read) and `report.csv` (to send).

The person usually wants volume ("200 by tomorrow"). Volume only helps if every row is true. **Never invent an email, a website or a fact about a company.**

## 0. Set up (5 minutes, ask at most once)

Get these from the conversation or the person's memory. Ask only for what is missing:
- What the business sells, in one sentence, and the price range if known.
- Countries to cover and the language of the outreach. Any Latin American country works; Brazil is written in Portuguese automatically.
- Its unfair advantage: a founder background, a past client or a niche it knows well. This decides the priority segments.
- Target volume and deadline.
- Any conflict of interest. Example: the sender works at a regulator of the sector. If so, the emails must never use that role.

Copy `assets/business.example.yaml` to the working folder as `business.yaml` and fill it in: sender, signature, and the segments with their offer, value line, focus and CTAs. If some leads will be in another language (Brazil → pt), fill the `i18n.<lang>` block too; `compose.py` stops and says so if it is missing. If the person is not there to answer, make reasonable choices and state them at the top of the report.

Create a task list: segments → research batches → scan + verify → compose → build → check.

## 1. Plan segments before searching

Write 6–12 segments into `business.yaml`. For each one, note the typical offer and which signals reveal need (see `references/signals.md`). Put the segments that match the unfair advantage first. Spread across sizes: startups, pymes, mid-size companies, institutions, gremios/federations (one "yes" there can open dozens of members) and agencies (as white-label partners).

## 2. Research with the source ladder

Read `references/sources.md`, then `references/countries/README.md` and only the files of the countries in scope (e.g. `countries/mx.md`). Each lists the registries, gremios and directories per segment, plus ready-made search queries in the local language. Work from dense sources to thin ones:
1. Official registries (regulators publish certified operators with institutional emails, often 50+ per page or PDF).
2. Federations and gremios that list their members.
3. Sector directories (supplier portals, startup directories, tourism registries).
4. Company websites, on the contact page.
5. Targeted searches: `"contacto@" <industry> <city>` or `"info@" <industry> <country>`.

Rules that save context and time:
- Ask fetch tools for compact output: `"Name | web | email | what they do ≤12 words"`. One page of a registry is worth 20 searches.
- Run independent searches in parallel.
- **Every 20–50 leads, append them to a `leads_<batch>.jsonl` file.** Never hold hundreds of leads only in context.
- Keep a `PLAN.md` with the state of the work, so it can resume if context is lost.
- If a fetch is blocked, do not get around it. Try a search restricted to that site instead, or move on.

## 3. Write each lead correctly

One JSON object per line. The fields are described in `scripts/leads.py` (`FIELDS`). The key rules:
- `country` is the ISO code (`CL`, `MX`, `BR`…; `python scripts/leads.py countries` lists them). It sets the email language and groups the report.
- `email` holds only an address you actually saw published. Otherwise leave it empty and fill `contact_route`, for example `"formulario en sitio"`, `"tel +56 2 …"`, `"LinkedIn del fundador"` or `"perfil: descubre.vc/x"`.
- `source` says where the data came from.
- `summary` is a noun phrase about what the company does, with no verb and no opinion. Example: "Escuela de vuelo en Las Condes con simulador A320".
- `signal` is what you observed. It is internal and the composer softens it. Examples: "usa gmail", "sitio sin https", "plantilla sin completar: 'Nombre del Equipo'", "© 2021 en el footer", "ronda pre-semilla 2026".
- `offer` is what you would build for this specific company, in client-facing words, written so it can follow "Lo que les propondría concretamente:".
- `hook` is optional: an observation in your own words that completes "me llamó la atención que …".
- `notes` holds anything internal ("ciclo largo", "contacto vía amigo"). It never reaches the email.
- Prefer generic company inboxes over personal ones. Skip individuals' personal emails unless the source is an official public registry of that business.

## 4. Scan, verify, compose, build

```bash
python scripts/leads.py validate leads_*.jsonl          # schema, duplicates, missing contacts
python scripts/scan_sites.py leads.jsonl -o leads.scanned.jsonl     # visits each site, fills `signal` + `checks`
python scripts/verify_emails.py leads.scanned.jsonl -o leads.ok.jsonl  # syntax, MX, role/free inbox, domain match
python scripts/compose.py business.yaml leads_*.jsonl -o composed.jsonl
python scripts/build_report.py business.yaml composed.jsonl -o report   # report.pdf + report.csv
```

`scan_sites.py` needs network access from the shell; if it is blocked, skip it and keep the signals you saw while browsing. Its findings are hints: look at the site before an email mentions one. `verify_emails.py` uses `dnspython` for MX lookups when installed and falls back to offline checks. Fix or drop every address flagged `email inválido` or `email sin MX`.

`compose.py` writes the subject and body for every lead, in each lead's language. Opening and CTA variants are chosen by a hash of the company name, so no two emails are identical. It softens signals through `assets/signals.yaml` and refuses to put `notes` into an email. Install dependencies with `pip install reportlab pyyaml` if they are missing.

## 5. Check before delivering

- Read 5 random emails out loud. Fix any phrase that sounds templated, rude or internal.
- `leads.py validate` must report zero errors and zero duplicates.
- If any lead is in Portuguese, read two of those emails too.
- Open the PDF: the summary counts must be right, the index must be readable and the A-priority cards highlighted.
- State honestly what was and wasn't done. Examples: "personalization comes from each company's site and public listing, not a fresh visit to every site"; "startups have no public email, so contact them via form or LinkedIn".

## 6. Deliver

Send the PDF and the CSV. In the reply, give the totals (leads, with email, A-priority), the three best first moves and the gaps. Read `references/compliance.md` (it has the data-protection law of each country) and include its sending plan: 15–25 emails a day, one by one, with a follow-up at 4–5 business days and a last one at 10. **Never send emails on the person's behalf unless they explicitly ask and approve each batch.**
