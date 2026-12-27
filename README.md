# EzShare

Aplicación de escritorio para descubrir otras instancias de EzShare dentro de la misma red local. La transferencia de archivos aún no está implementada.

## Ejecutar

```powershell
.\.venv\Scripts\python.exe main.py
```

## Descubrimiento local

EzShare usa UDP en el puerto `48900`. Cada equipo anuncia su presencia y el botón **Refrescar** envía una consulta inmediata; los equipos que la reciben responden directamente al solicitante.

Para probarlo, ejecuta la misma versión de EzShare en dos equipos conectados a la misma red. Si uno no aparece:

- Comprueba que no se use una red Wi-Fi de invitados o aislamiento de clientes.
- Permite UDP `48900` en los firewalls de ambos equipos, limitándolo a redes privadas/de confianza.
- En Linux con UFW, puedes ejecutar: `sudo ufw allow 48900/udp`.

El protocolo de descubrimiento sólo comparte el nombre del equipo, un identificador de EzShare y la dirección IP local. No abre servicios de transferencia ni envía archivos.
