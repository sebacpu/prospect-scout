# Paquetes por país (Latinoamérica)

Lee solo el archivo del país que vas a prospectar. Cada uno trae:
- **Fuentes por segmento**: registros oficiales, gremios y directorios donde suele haber listados densos.
- **Búsquedas sugeridas**: plantillas para el buscador. Úsalas tal cual o cambia el rubro y la ciudad.
- **Datos personales**: la ley vigente y lo que implica para correos B2B. Resumen en `../compliance.md`.

Estado: `probado` = usado en una prospección real. `por probar` = nombres de organismos verificados, pero las URL y el formato de los listados se confirman en el momento. Si una fuente cambió, búscala por nombre y no adivines la URL.

| Código | País | Idioma | Archivo | Estado |
|---|---|---|---|---|
| CL | Chile | es | cl.md | probado |
| AR | Argentina | es | ar.md | por probar |
| BR | Brasil | pt | br.md | por probar |
| MX | México | es | mx.md | por probar |
| CO | Colombia | es | co.md | por probar |
| PE | Perú | es | pe.md | por probar |
| UY | Uruguay | es | uy.md | por probar |
| EC | Ecuador | es | ec.md | por probar |
| BO | Bolivia | es | bo.md | por probar |
| PY | Paraguay | es | py.md | por probar |
| VE | Venezuela | es | ve.md | por probar |
| CR, PA, GT, HN, SV, NI, DO, CU, PR | Centroamérica y Caribe | es | centroamerica-caribe.md | por probar |

Pon el código en el campo `country` de cada prospecto. Con eso el reporte agrupa por país y los prospectos de Brasil se escriben en portugués.

Búsquedas que sirven en cualquier país (cambia `<país>`, `<ciudad>` y `<rubro>`):
- `"contacto@" <rubro> <ciudad>` · `"info@" <rubro> <país>` · `site:.<tld> "<rubro>" "contacto"`
- `<rubro> <ciudad> "nuestros clientes"` (empresas establecidas que ya invierten)
- `<rubro> <país> "© 2019"` o `"© 2020"` (sitios sin actualizar)
- `site:wixsite.com OR site:webnode.<tld> <rubro> <ciudad>` (sitios en constructores gratuitos)
- `<rubro> <país> "reservas por whatsapp"` (procesos manuales)
