# Fulgencio Project

Aplicación Next.js (`front/`) y FastAPI (`back/`) para registrar usuarios,
obtener una foto, generar caricaturas con el gateway externo de imágenes
`gpt-image-2` y solicitar su dibujo al robot mediante Firebase.

## Flujo y responsabilidades

- PostgreSQL `users` es la fuente de usuarios, IDs y caricaturas. La Raspberry los
  lee por la API (`/robot`), nunca de la base.
- `database.py` controla transacciones, esquema y registro idempotente por request_id.
- `images.py` llama a `/v1/images/edits` con la virtual key de imágenes.
- `photo_service.py` guarda antes de devolver el ID y bloquea la fila al generar.
- `robot_service.py` consulta PostgreSQL y publica la orden mediante `robot_protocol.py`.
- El contrato de robot_protocol debe ser idéntico al del repositorio del robot.
- Firebase coordina `status`, `current_user`, `robot_action` y recibos `robot_requests`.
- La reserva de idle y publicación es una transacción. No sobrescribir una orden ocupada.
- Las páginas son `/photo/*` y `/refill`; `/` redirige a `/photo`.
- La web habilita Draw now! solo con idle y conexión Firebase, permite repetir
  al terminar y conserva request_id ante respuestas inciertas.

## Configuración y comprobaciones

No guardar secretos en Git ni en el frontend. Usar `back/.env` y variables del
despliegue. Para el navegador solo se exponen configuración pública Firebase
y URL de API. Consultar README y los ejemplos de entorno.

Probar con servicios simulados; nunca mover hardware en pruebas automáticas.
Ejecutar unittest de back/tests y npm test, npm run lint y npm run build en front.
Mantener las dependencias y assets limitados al registro, foto, dibujo y refill.
