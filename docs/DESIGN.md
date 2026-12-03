# Diseño de Prospect Scout

## Qué problema resuelve

Un estudio, una consultora o una startup B2B necesita clientes y no tiene equipo comercial. Prospect Scout convierte una descripción del negocio en una base de prospectos con contacto verificado, una reseña de cada empresa, la señal que muestra que te necesita y un correo escrito para esa empresa. El resultado sale en PDF (para leer) y en CSV (para enviar).

## El procedimiento (lo que funcionó)

1. **Perfil del negocio.** Qué vende, a quién, en qué país, qué ventaja injusta tiene (por ejemplo, un fundador que viene de un rubro conoce bien a sus clientes potenciales).
2. **Mapa de segmentos.** Cada segmento tiene su oferta típica (qué le vendes) y las señales que delatan necesidad.
3. **Escalera de fuentes.** De mejor a peor:
   1. Registros oficiales (reguladores, ministerios), que traen correos institucionales al día y en volumen.
   2. Federaciones y gremios con listado de socios.
   3. Directorios sectoriales (proveedores mineros, turismo, startups).
   4. El sitio de cada empresa (página de contacto).
   5. Búsquedas con `"contacto@"` / `"info@"` más rubro y ciudad.
   Una sola página de un registro oficial puede rendir más que 20 búsquedas.
4. **Captura por lotes.** Cada 20–50 prospectos se escribe un archivo JSONL. Si la sesión se corta, no se pierde nada.
5. **Señales.** Por cada empresa se anota lo que se observó y no lo que se supone: correo Gmail como canal oficial, sitio sin HTTPS, plantilla a medio terminar, copyright viejo, formularios manuales, reservas por WhatsApp, ronda reciente, empresa nueva, premio reciente.
6. **Prioridad.** A = señal concreta o encaje directo con la ventaja del negocio; B = encaje claro sin urgencia; C = cuenta grande o ciclo largo.
7. **Redacción.** El correo se arma con la señal (suavizada), la oferta específica, la propuesta de valor del segmento y un cierre por segmento. Las aperturas y cierres varían para que no haya dos correos iguales.
8. **Control de calidad.** Las notas internas nunca llegan al correo, no se inventan correos y los duplicados se eliminan. Se revisan algunos correos al azar y se lee el PDF.
9. **Entrega.** PDF con resumen, plan de envío, índice de contactos y una ficha por prospecto, más un CSV para combinación de correspondencia.

## Lecciones que el skill deja escritas como reglas

- **Nunca inventar un correo.** Si no se encontró, se deja la vía de contacto (formulario, LinkedIn, teléfono).
- **Separar lo interno de lo que ve el cliente.** Los campos `notes` e `internal` no se usan en el correo.
- **Suavizar la señal.** «Sitio obsoleto» se convierte en «el diseño del sitio ya no refleja el nivel de la empresa».
- **Las descripciones tienen forma de frase nominal.** El correo no puede asumir un verbo («X monitoreo de obras» suena mal).
- **Conflicto de interés.** Si el remitente trabaja en un regulador del sector, no se usa ese cargo como argumento de venta.
- **Correo en frío responsable.** Se prefieren casillas genéricas, el correo incluye una línea de baja y se envían entre 15 y 25 por día de a uno.
- **El contexto es finito.** Hay que preferir fuentes densas, pedir a las herramientas listas compactas y escribir a disco seguido.

## Arquitectura

```
skills/prospect-scout/
  SKILL.md                  instrucciones para el agente (flujo + reglas)
  references/
    sources.md              escalera de fuentes
    countries/              fuentes, búsquedas y ley de datos por país
    signals.md              catálogo de señales → oferta
    email-style.md          estructura del correo, tono, asuntos, seguimiento
    compliance.md           correo en frío, ley de datos por país, conflicto de interés
  scripts/
    leads.py                esquema, validación, dedupe, prioridad, países
    scan_sites.py           detecta señales en cada sitio
    verify_emails.py        sintaxis, MX, casilla de rol o gratuita
    compose.py              asunto + correo por prospecto, en su idioma
    build_report.py         PDF (resumen, índice, fichas) + CSV
  assets/
    business.example.yaml   perfil del negocio: remitente, segmentos, ofertas, CTA, i18n
    signals.yaml            señal observada → frase suavizada (es / pt)
    locales/                frases fijas por idioma
examples/leads.sample.jsonl prospectos ficticios
tests/                      pruebas sin red
```

Flujo de datos: `*.jsonl` (lo que escribe el agente) → `leads.py validate` → `scan_sites.py` → `verify_emails.py` → `compose.py` → `build_report.py` → `report.pdf` + `report.csv`.

## Esquema de un prospecto (JSONL, una línea por empresa)

| campo | obligatorio | uso |
|---|---|---|
| name | sí | nombre comercial |
| segment | sí | clave de segmento definida en business.yaml |
| country | recomendado | código ISO; define idioma y agrupa el reporte |
| website | no | dominio o URL |
| email | no | solo si se vio publicado |
| contact_route | si no hay email | formulario, teléfono, LinkedIn, perfil |
| source | sí | URL o nombre de la fuente donde se obtuvo |
| summary | sí | qué hace la empresa (frase nominal, una línea) |
| signal | no | lo observado que delata necesidad (interno, se suaviza) |
| offer | sí | qué le venderías a esta empresa en particular |
| hook | no | frase propia para abrir el correo («me llamó la atención que…») |
| priority | no | A/B/C; si falta, se calcula |
| checks | no | lo escriben scan_sites y verify_emails |
| notes | no | interno, nunca va al correo |

## Hoja de ruta

- Que la comunidad pruebe los paquetes de cada país y los marque como `probado`.
- Exportar borradores a Gmail (con aprobación del usuario, nunca envío automático).
- Seguimiento de respuestas y bajas en el mismo JSONL.

## Decisiones de diseño

- **Idiomas por archivo, no en el código.** Las frases fijas viven en `assets/locales/<lang>.yaml`; los textos propios del negocio en otro idioma, en `i18n.<lang>` de business.yaml. Agregar un idioma no toca Python.
- **El idioma sale del país.** `language` del prospecto → idioma por defecto de su `country` → idioma del negocio.
- **Señales detectadas = pistas.** `scan_sites.py` escribe en `checks` todo lo que encontró y solo llena `signal` si estaba vacío. La detección es una función pura (`analyze`) probada con HTML de ejemplo, porque muchos entornos de agentes no tienen red desde la terminal.
- **Sin sondeo SMTP.** Verificar buzones conectándose al servidor es poco confiable y varios proveedores lo tratan como abuso; basta con sintaxis + MX.
- **Fuentes por país con búsquedas, no con URL adivinadas.** Los nombres de organismos se verificaron; las URL cambian, así que el agente las busca por nombre.
