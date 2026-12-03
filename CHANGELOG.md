# Changelog

## 0.1.0 (2026-12-03)

Primera versión.

- `SKILL.md` con el flujo completo: perfil, segmentos, búsqueda por fuentes, captura en JSONL, revisión y entrega.
- Fuentes por país para Latinoamérica en `references/countries/` (Chile probado, el resto pendiente) y resumen de leyes de datos personales en `compliance.md`.
- `leads.py`: esquema, validación, duplicados, prioridad y países.
- `scan_sites.py`: detecta HTTPS, constructores gratuitos, plantillas sin completar, Gmail/Hotmail visible, copyright viejo, sitios no responsive y tecnología antigua.
- `verify_emails.py`: sintaxis, MX, casillas de rol o gratuitas y dominio distinto al sitio.
- `compose.py`: un correo por empresa, en español o portugués según el país.
- `build_report.py`: PDF y CSV.
- Ejemplo ficticio, leads de muestra y tests sin red.
