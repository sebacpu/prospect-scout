# Envío responsable

Esto no es asesoría legal. Antes de una campaña, revisa la ley del país de los destinatarios (tabla abajo) y, si el volumen es grande, consulta a un abogado local.

## Reglas que el skill aplica en todos los países

- **Solo datos publicados por la propia empresa o por un registro oficial.** Nada comprado, nada inventado.
- **Preferir casillas genéricas** (contacto@, info@, ventas@, contato@) antes que correos personales.
- **Pertinencia:** cada correo explica por qué le escribes a esa empresa en particular.
- **Identificación clara:** quién escribe, de qué empresa y cómo contactarlo.
- **Línea de baja en todos los correos**, y quien pida no recibir más se respeta para siempre.
- **No compartir ni vender la base.** Guárdala solo mientras dure la prospección.
- **El agente nunca envía correos por su cuenta.** A lo más prepara borradores, y solo si el usuario lo pide y aprueba cada tanda.

## Ley por país (estado a diciembre de 2026)

| País | Ley | Notas |
|---|---|---|
| Chile | Ley 19.628 (vigente) · Ley 21.719 | La 21.719 crea la Agencia de Protección de Datos Personales. La Ley 21.855 (nov. 2026) aplazó su vigencia al 15 de octubre de 2027 |
| Argentina | Ley 25.326 | Autoridad: AAIP |
| Brasil | LGPD, Lei 13.709/2018 | Autoridad: ANPD. En B2B se suele usar interés legítimo con opción de baja |
| México | LFPDPPP 2025 | Publicada el 20 mar. 2025, vigente desde el 21 mar. 2025; reemplazó la ley de 2010 |
| Colombia | Ley 1581 de 2012 · Decreto 1377 de 2013 | Autoridad: SIC |
| Perú | Ley 29733 · D.S. 016-2024-JUS | Nuevo reglamento publicado el 30 nov. 2024 |
| Uruguay | Ley 18.331 (2008) | Autoridad: URCDP |
| Ecuador | LOPDP (2021) | |
| Costa Rica | Ley 8968 (2011) | Autoridad: PRODHAB |
| Paraguay | Ley 7593/2025 | Promulgada el 27 nov. 2025; requiere reglamentación dentro de 24 meses antes de aplicarse |
| Bolivia | Sin ley general | Normas sectoriales y garantía constitucional |
| Panamá, Rep. Dominicana, Nicaragua, Cuba, Guatemala, Honduras, El Salvador, Venezuela | Ver `countries/` | Marcadas "verificar": confírmalas antes de citarlas |
| Puerto Rico / EE.UU. | CAN-SPAM | Dirección física y opción de baja obligatorias |
| Unión Europea | GDPR | Si prospectas filiales europeas |

Las leyes cambian (el aplazamiento chileno se publicó en noviembre de 2026). Si una campaña depende de la fecha de vigencia, búscala de nuevo antes de enviar.

## Plan de envío

- Entre 15 y 25 correos al día, de a uno y desde la casilla del dominio propio. No uses herramientas de envío masivo en la primera ronda.
- Corre `scripts/verify_emails.py` antes: los rebotes dañan la reputación del dominio.
- Los de prioridad A van primero, y antes de enviar conviene mirar 30 segundos su sitio.
- Seguimiento a los 4–5 días hábiles y un último a los 10.
- Anota quién respondió, quién pidió no recibir más y quién rebotó, y actualiza el JSONL.

## Conflicto de interés

Si quien envía trabaja en un regulador, en un organismo público o en una empresa que fiscaliza o compra a los prospectos, sus correos no mencionan ese cargo ni lo usan como argumento. Además, debe revisar las normas de probidad o de su contrato antes de prospectar en ese sector.
