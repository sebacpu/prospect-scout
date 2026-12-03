# Escalera de fuentes

Va de la fuente más densa y confiable a la más delgada. Conviene bajar un peldaño solo cuando el anterior ya se agotó.

| Peldaño | Qué es | Rinde | Ejemplo de consulta |
|---|---|---|---|
| 1. Registro oficial | Lista de operadores certificados que publica un regulador o ministerio, a menudo en PDF | 50–400 empresas con correo institucional | `listado <tipo de certificado> vigente <regulador> pdf` |
| 2. Federación o gremio | Página de socios | 20–80 socios con contacto | `<federación> socios` · `clubes asociados` |
| 3. Directorio sectorial | Portales de proveedores, startups o turismo | 25 por página, a veces sin correo | `<directorio> <rubro> <región>` |
| 4. Sitio de la empresa | Página de contacto | 1 correo verificado | se abre directo |
| 5. Búsqueda dirigida | Fragmentos de buscador que muestran correos | 3–8 por búsqueda | `"contacto@" <rubro> <ciudad>` · `"info@" <rubro> <país>` |

## Trucos

- **Pide salida compacta al leer páginas:** `Lista TODAS las empresas: "Nombre | web | email | qué hace ≤12 palabras". Sin comentarios.` Así una página de directorio cuesta pocos tokens.
- **Directorios paginados** (`?page=N`): parte por las páginas del medio o del final, donde están las empresas chicas, que son las que más necesitan ayuda.
- **Señales en el mismo fragmento:** si el resultado muestra un `@gmail.com`, un «© 2019» o un «Nombre del Equipo», anótalo como `signal` de inmediato.
- **Si algo está bloqueado, sigue de largo.** Si un sitio rechaza la lectura, prueba con una búsqueda acotada a ese sitio (`site:dominio`) o pasa a la siguiente fuente. No uses cachés, espejos ni curl para saltarte el bloqueo.
- **Hay registros que se repiten en muchos países:** listas de operadores de aviación certificados, centros de formación certificados (OTEC/SENCE en Chile), prestadores de servicios turísticos registrados, contratistas de obras públicas, proveedores del Estado y miembros de cámaras de comercio.

## Paquetes por país

Las fuentes de cada país de Latinoamérica están en `countries/` (Chile probado; el resto con organismos verificados y búsquedas sugeridas). Lee `countries/README.md` y luego solo el archivo del país que vas a prospectar. Si agregas un país o pruebas uno, actualiza su archivo y cambia su estado a `probado`.
