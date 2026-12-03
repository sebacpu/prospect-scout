# Señales

Una señal es algo **observado** que muestra que una empresa necesita lo que vendes. Si es una suposición, no es una señal. La señal se anota en crudo en el campo `signal`, y `compose.py` la convierte en una frase amable usando `assets/signals.yaml`. Para agregar señales nuevas, edita ese archivo.

## Dónde mirar (30 segundos por sitio)

- **Barra del navegador:** ¿tiene HTTPS? ¿El dominio es propio o es un subdominio gratuito (webnode, wix, blogspot)?
- **Footer:** el año del copyright, el correo de contacto (¿Gmail o Hotmail?) y si la página dice «Diseño sin título», «Nombre del Equipo» o un teléfono `+56 9 0000 0000`.
- **Contacto:** si hay formulario, si funciona y si todo termina en WhatsApp.
- **Procesos:** si piden formularios por correo, pagos por transferencia manual o reservas sin confirmación.
- **Noticias:** rondas de inversión, premios, nuevas sedes, cambio de dueños o certificaciones recientes.
- **Plataforma:** si usan un Moodle antiguo, un LMS genérico o ninguno, y si tienen portal de alumnos o de clientes.

## Cómo influye en la prioridad

- **A:** una señal fuerte (sin HTTPS, plantilla sin completar, error visible, Gmail como canal oficial, empresa nueva o ronda reciente) **o** un encaje directo con la ventaja del negocio.
- **B:** encaja con lo que vendes, pero no muestra urgencia.
- **C:** cuenta grande, sector público (licitación) o un ciclo de venta largo.

Si el campo `priority` viene vacío, `leads.py` lo calcula con estas reglas.
