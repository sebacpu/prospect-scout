# Prospect Scout

Skill para agentes de IA (Claude Code, claude.ai) que arma una lista de clientes potenciales B2B, revisa sus sitios y correos, y genera un correo personalizado por empresa. Pensado para Latinoamérica: escribe en español y en portugués para Brasil.

*Agent skill that builds a B2B prospect list for Latin America, checks sites and emails, and drafts one cold email per company (Spanish / Portuguese).*

## Para quién

Lo hice para quienes venden desarrollo de software y no tienen a nadie en ventas: devs freelance, estudios chicos, pymes de software y startups B2B donde venden los mismos fundadores.

Le pides algo así al agente:

```
Búscame 100 clientes potenciales para mi estudio de desarrollo web en Chile y Perú.
Me interesan clínicas, colegios y pymes con sitios antiguos.
```

y te devuelve un `report.pdf` (resumen por segmento y país, índice de contactos y una ficha por empresa con el correo escrito) y un `report.csv` con lo mismo para mandarlo desde Gmail o subirlo a un CRM.

El agente no envía nada. Eso lo haces tú después de revisar.

## Cómo funciona

Es un skill: una carpeta con un `SKILL.md` (instrucciones para el agente) y scripts en Python. El agente hace la investigación con su búsqueda web; los scripts hacen el resto y no gastan tokens.

```
perfil del negocio (business.yaml)
  -> segmentos con su oferta y señales
  -> búsqueda: registros oficiales, gremios, directorios, sitios
     (se guarda en leads_*.jsonl cada 20-50 empresas)
  -> leads.py          valida, quita duplicados, prioriza A/B/C
  -> scan_sites.py     revisa cada sitio (HTTPS, año del ©, Gmail, plantillas sin terminar...)
  -> verify_emails.py  sintaxis y MX de cada correo
  -> compose.py        asunto + correo por empresa
  -> build_report.py   PDF y CSV
```

Cada correo usa lo que se observó de esa empresa: qué hace, una señal concreta (por ejemplo, que agenda por WhatsApp o que el sitio no tiene HTTPS) y qué le ofrecerías. La señal se reescribe en un tono amable antes de entrar al correo, y el campo `notes` nunca sale.

Un ejemplo con datos ficticios:

```
Asunto: Clínica Dental Sonrisa Clara: una idea concreta para la agenda y la atención de sus pacientes

Hola, equipo de Clínica Dental Sonrisa Clara:

Les escribe Camila Rojas, de Estudio Ejemplo. Diseñamos y desarrollamos software a medida.
Mirando su sitio y su información pública: clínica dental con tres sillones en Ñuñoa.
Además noté algo puntual: las reservas se coordinan a mano por WhatsApp.

Lo que les propondría concretamente: una agenda en línea con recordatorios automáticos. ...
```

## Instalación

Necesitas Python 3.9+ y un agente que soporte skills con `SKILL.md` y tenga búsqueda web.

Claude Code:

```bash
git clone https://github.com/sebacpu/prospect-scout
cp -r prospect-scout/skills/prospect-scout ~/.claude/skills/
pip install -r prospect-scout/requirements.txt
```

claude.ai: comprime `skills/prospect-scout` en un zip y súbelo en la sección de skills de la configuración.

Después basta con pedirle prospectos al agente; el skill se carga solo.

## Solo los scripts

Si ya tienes tu lista de empresas:

```bash
cd skills/prospect-scout
cp assets/business.example.yaml business.yaml   # edita tu negocio, segmentos y firma
python scripts/leads.py validate mis_leads.jsonl
python scripts/scan_sites.py mis_leads.jsonl -o scan.jsonl     # necesita red
python scripts/verify_emails.py scan.jsonl -o ok.jsonl          # MX usa dnspython
python scripts/compose.py business.yaml ok.jsonl -o composed.jsonl
python scripts/build_report.py business.yaml composed.jsonl -o report
```

Para probar sin datos propios está `examples/leads.sample.jsonl` (empresas inventadas).

## Formato

Un JSON por línea. Todos los campos están documentados en `scripts/leads.py`.

```json
{"name": "OTEC Faena Segura", "segment": "education", "country": "CL",
 "website": "faenasegura.cl", "email": "info@faenasegura.cl",
 "source": "Registro SENCE",
 "summary": "Capacitación en seguridad industrial y trabajo en altura",
 "signal": "copyright viejo (2020)",
 "offer": "un aula virtual propia con certificados verificables por QR",
 "notes": "interno, no va al correo"}
```

Obligatorios: `name`, `segment`, `source`, `summary` y `offer`. `country` es el código ISO (CL, MX, BR...) y define el idioma del correo. `email` va solo si estaba publicado; si no, se llena `contact_route` (formulario, teléfono, LinkedIn).

## Consumo de tokens

Los scripts corren local, así que el gasto está solo en la investigación del agente. Una estimación gruesa:

| Empresas | Búsquedas y lecturas | Tokens aprox. |
|---|---|---|
| 50 | 20-40 | 100k-300k |
| 150 | 50-100 | 300k-800k |
| 500+ | cientos | millones, repartido en varias sesiones |

Lo que más cambia el número es la fuente. Un PDF de un registro oficial puede traer 50 empresas con correo en una sola lectura; buscar empresa por empresa sale bastante más caro. Sobre 150-200 empresas conviene seguir en otra sesión (todo queda guardado en los JSONL). Si usas un plan con límite, como los de claude.ai, una prospección grande se puede comer buena parte del cupo.

Estos números no están medidos con rigor. Si mides los tuyos, abre un issue.

## Riesgos

- **Datos falsos.** El skill le prohíbe al agente inventar correos o datos, pero revisa igual las empresas de prioridad A antes de escribirles.
- **Caer en spam.** Pasa `verify_emails.py` antes de enviar y manda 15-25 correos al día, uno por uno, desde tu dominio. Nada de envíos masivos en la primera ronda.
- **Datos personales.** Usa solo datos que la empresa publicó y deja siempre la línea para darse de baja. En `references/compliance.md` hay un resumen de la ley de cada país (no es asesoría legal).
- **Señales mal detectadas.** `scan_sites.py` puede equivocarse. Lo que encuentra queda en `checks` como pista; abre el sitio antes de mencionarlo en un correo.
- **Sin red en la terminal.** Si el entorno no tiene salida a internet, `scan_sites.py` lo detecta y se detiene en vez de marcar todos los sitios como caídos.
- **Conflicto de interés.** Si trabajas en un organismo que regula o le compra al sector, no lo uses como argumento. El skill pregunta por esto al inicio.

## Limitaciones

- Solo encuentra lo que está publicado. Muchas startups no tienen correo visible y quedan con contacto por formulario o LinkedIn.
- La personalización depende de cuánto alcanzó a revisar el agente.
- Las fuentes de Chile están probadas. Las de los otros países tienen los organismos y búsquedas revisados, pero falta usarlas en una prospección real.

## Estructura

```
skills/prospect-scout/
  SKILL.md
  references/     fuentes, fuentes por país, señales, estilo de correo, compliance
  scripts/        leads, scan_sites, verify_emails, compose, build_report
  assets/         business.example.yaml, signals.yaml, locales/ (es, pt)
examples/         leads de ejemplo
tests/            python tests/test_pipeline.py (no necesita red)
docs/DESIGN.md
```

## Contribuir

Si usas las fuentes de tu país (`references/countries/`), cuéntame qué funcionó y qué no, o manda un PR y márcalo como `probado`. También sirven nuevos idiomas (un archivo en `assets/locales/`) y señales nuevas en `signals.yaml`.

## Licencia

MIT. Hecho por [Edvance](https://edvance.cl).
