<div align="center">

# NodOpera · Portal de soporte

**Módulo propio sobre Odoo 19 Community** para que los clientes de NodOpera levanten tickets, sigan su avance y consulten sus equipos. En producción en [portal.nodopera.com](https://portal.nodopera.com).

![Odoo](https://img.shields.io/badge/Odoo-19%20Community-714B67?logo=odoo&logoColor=white)
![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Cloudflare](https://img.shields.io/badge/Cloudflare-Tunnel-F38020?logo=cloudflare&logoColor=white)

</div>

> **English:** Custom Odoo 19 module powering the customer support portal of NodOpera, my IT services company.
> Customers open tickets, track progress and see their registered equipment; technicians work a kanban in the backend.
> Record rules isolate each customer's data. Deployed with Docker on a self-hosted server behind Cloudflare Tunnel,
> with a one-command release script that backs up the database and rolls back automatically if the health check fails.

> **Versión de portafolio.** El módulo completo es producto de NodOpera y vive en un repositorio privado.
> Aquí están las capturas, la arquitectura y dos archivos de muestra. Las capturas usan datos de demostración.

---

## Qué ve el cliente

| Inicio del portal | Mis equipos |
|---|---|
| ![Inicio](docs/capturas/01-inicio-portal.jpg) | ![Equipos](docs/capturas/02-mis-equipos.jpg) |
| **Levantar ticket** | **Detalle y seguimiento** |
| ![Nuevo ticket](docs/capturas/03-levantar-ticket.jpg) | ![Detalle](docs/capturas/04-detalle-ticket.jpg) |

## Qué resuelve

Una pyme con equipos de cómputo, impresoras, cámaras y red reporta fallas por WhatsApp y se pierde el seguimiento.
El portal da a cada cliente un solo lugar para reportar, ver en qué va cada caso y tener inventariados sus equipos,
y a los técnicos un tablero por estado con historial completo.

| Pieza | Qué hace |
|---|---|
| `nodopera.ticket` | Folio `TK-AAAA-####`, cliente, equipo, prioridad, estado (Recibido → Asignado → En atención → Resuelto), técnico, canal de entrada, calificación, conversación y adjuntos |
| `nodopera.equipment` | Inventario por cliente: tipo, marca/modelo, serie, código QR, ubicación, garantía y estado |
| `nodopera.service` | Proyectos contratados con etapas, avance calculado, siguiente paso, a quién le toca y estado de pago |
| Backend | Kanban por estado con botones "Tomar ticket" y "Marcar resuelto" |
| Portal | `/my/soporte`, `/my/tickets`, `/my/tickets/new`, `/my/equipos`, con la marca de NodOpera |
| Seguridad | Reglas de registro: un usuario del portal solo ve tickets, equipos y servicios de su propia empresa ([muestra](codigo-muestra/security.xml)) |

## Modelo de datos

```mermaid
erDiagram
    RES_PARTNER ||--o{ NODOPERA_EQUIPMENT : "tiene"
    RES_PARTNER ||--o{ NODOPERA_TICKET : "abre"
    RES_PARTNER ||--o{ NODOPERA_SERVICE : "contrata"
    NODOPERA_EQUIPMENT ||--o{ NODOPERA_TICKET : "falla reportada"
    NODOPERA_SERVICE ||--o{ NODOPERA_SERVICE_STAGE : "etapas"
    RES_USERS ||--o{ NODOPERA_TICKET : "técnico asignado"
```

## Infraestructura y despliegue

```mermaid
flowchart LR
    Dev[Mac de desarrollo] -->|publicar.sh| GH[GitHub privado]
    Dev -->|SSH| PC[Servidor propio · WSL2]
    subgraph PC
        direction TB
        D[deploy-prod.sh] --> B[(Respaldo pg_dump)]
        D --> U[Actualiza módulo]
        U --> H{¿/web/login responde 200?}
        H -- no --> R[Rollback automático<br/>al commit anterior]
        O[Odoo 19 + PostgreSQL<br/>Docker Compose · 127.0.0.1]
    end
    CF[Cloudflare Tunnel] --> O
    Cliente((Cliente)) -->|portal.nodopera.com| CF
```

- **Un comando para publicar:** valida Python y XML, hace commit, sube, respalda la base (últimos 10 respaldos), actualiza el módulo y verifica salud. Si falla, regresa solo a la versión anterior.
- **Nada expuesto directo:** Odoo escucha solo en localhost; la entrada es por Cloudflare Tunnel con `proxy_mode` y `list_db = False`.
- **Secretos fuera de git:** `.env` y la configuración de producción viven solo en el servidor.
- **Respaldo diario** de base y filestore con retención de 14 días.

## Código de muestra

- [`codigo-muestra/ticket.py`](codigo-muestra/ticket.py): modelo de ticket con folio por secuencia, transición automática a "Asignado" al poner técnico, fecha de cierre, kanban con columnas fijas y URL de acceso al portal.
- [`codigo-muestra/security.xml`](codigo-muestra/security.xml): aislamiento de datos entre clientes del portal.

## Siguiente

Avisos y creación de tickets por WhatsApp con el [bot de NodOpera](https://github.com/ulys3s/nodopera-whatsapp) (n8n), app del técnico con fotos y firma, QR por equipo y reportes de SLA por cliente.

---

[nodopera.com](https://nodopera.com) · Ulises Pérez González · [LinkedIn](https://www.linkedin.com/in/ulises-p%C3%A9rez-gonz%C3%A1lez-6bb0b4223)
