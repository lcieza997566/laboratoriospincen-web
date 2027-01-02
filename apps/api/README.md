# DiptoKill API — Backend FastAPI

API para el e-commerce de DiptoKill-Bt®: catálogo, cotizaciones, pedidos, pagos con Mercado Pago, webhooks y panel de administración.

## Estructura

```
apps/api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app, rutas, lifespan
│   ├── settings.py      # Configuración (pydantic Settings, .env)
│   ├── db.py            # SQLAlchemy engine, session factory
│   ├── models.py        # Modelos SQLAlchemy (Order, Event, etc.)
│   ├── validation.py    # Validaciones (PROVINCIAS, etc.)
│   ├── catalog.py       # Catálogo de productos (JSON/DB)
│   ├── orders.py        # Lógica de creación de pedidos
│   ├── mercadopago.py   # Cliente Mercado Pago (preferencias, webhooks)
│   ├── notify.py        # Notificaciones por email
│   ├── arbovirus.py     # Servicio de tablero epidemiológico
│   └── tools/           # Utilidades varias
├── alembic/             # Migraciones de base de datos
├── tests/               # Tests (pytest)
├── requirements.txt     # Dependencias Python
├── .env.example         # Ejemplo de variables de entorno
└── .env                 # Variables reales (no commitear)
```

## Variables de entorno

En Railway, configurar estos valores en **Service → Variables**. No guardar contraseñas ni tokens en Git.

```
# SQLite debe quedar dentro del punto de montaje del volumen persistente.
# Reemplazar /app/data por el Mount Path real del volumen en Railway.
DATABASE_URL=sqlite:////app/data/diptokill.db

# Seguridad
APP_API_KEY=(clave pública usada por la tienda)
ADMIN_API_KEY=(clave privada para endpoints administrativos heredados)

# Mercado Pago
MP_ACCESS_TOKEN=(token de producción solo después de aprobar el lanzamiento)
MP_WEBHOOK_SECRET=(secreto del webhook)

# Alertas por email
SMTP_HOST=(servidor SMTP del proveedor de correo)
SMTP_PORT=587
SMTP_USER=(cuenta SMTP)
SMTP_PASSWORD=(contraseña de aplicación SMTP)
SMTP_FROM=(remitente autorizado por el proveedor)
ORDER_NOTIFICATION_EMAIL=info@laboratoriospincen.com.ar

# Tablero interno; no reutilizar la contraseña expuesta en el chat.
DASHBOARD_USERNAME=lcieza@diptokill-bt.com.ar
DASHBOARD_PASSWORD=(clave nueva de al menos 16 caracteres)
DASHBOARD_SESSION_SECRET=(secreto aleatorio de al menos 32 caracteres)

# Mantener false hasta aprobar el lanzamiento.
STORE_SALES_ENABLED=false

# Contacto
WHATSAPP_NUMBER=5491171102222

# Empresa
COMPANY_NAME=Laboratorios Pincen S.A.
COMPANY_CUIT=30-70923985-2
PAYMENT_ALIAS=(alias bancario, si se informa transferencia directa)

# URLs
PUBLIC_BASE_URL=https://institucional.laboratoriospincen.com.ar
API_BASE_URL=https://diptokill-api-production.up.railway.app
```

Para obtener el punto de montaje, abrí el proyecto de Railway, seleccioná el servicio de la API y entrá en **Volumes**. Abrí el volumen conectado y copiá el **Mount Path** de su configuración (no supongas que es `/app/data`). El archivo SQLite debe quedar dentro de esa ruta. Si el servicio aún no tiene un volumen, agregá uno antes de cambiar `DATABASE_URL`; cambiar la ruta puede hacer que la API abra una base nueva en vez de la actual.

El tablero se publica en `https://diptokill-api-production.up.railway.app/admin`. Requiere `DASHBOARD_PASSWORD` y `DASHBOARD_SESSION_SECRET`. El botón **Probar email** valida el envío desde la API. Las ventas quedan bloqueadas mientras `STORE_SALES_ENABLED=false`.

Las credenciales y la documentación oficial de PAQ.AR son necesarias para generar etiquetas por API; mientras tanto, el tablero permite cargar manualmente el seguimiento.

## Comandos

```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar en desarrollo
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Ejecutar con gunicorn (producción)
gunicorn -k uvicorn.workers.UvicornWorker -w 4 -b 127.0.0.1:8000 app.main:app

# Migraciones (Alembic)
alembic revision --autogenerate -m "descripcion"
alembic upgrade head

# Tests
pip install pytest
pytest tests/ -v

# Health check
curl http://localhost:8000/health
```

## Endpoints principales

| Método | Ruta | Descripción | Auth |
|--------|------|-------------|------|
| GET | `/health` | Estado de la API y configuración | No |
| GET | `/v1/catalog` | Catálogo de productos | APP_API_KEY |
| POST | `/v1/quote` | Cotizar carrito | APP_API_KEY |
| POST | `/v1/orders` | Crear pedido | APP_API_KEY |
| GET | `/v1/orders/{code}` | Ver pedido | APP_API_KEY + token |
| POST | `/v1/orders/{code}/mercadopago` | Retry checkout MP | APP_API_KEY + token |
| GET | `/v1/privacy` | Política de privacidad | No |
| GET | `/v1/arbovirus` | Tablero epidemiológico | APP_API_KEY |
| POST | `/webhooks/mercadopago` | Webhook de pagos MP | Firma MP |
| GET | `/admin/orders` | Listar pedidos (admin) | ADMIN_API_KEY |
| POST | `/admin/orders/{code}/status` | Cambiar estado pedido | ADMIN_API_KEY |
| POST | `/admin/orders/{code}/anonymize` | Supresión de datos (Ley 25.326) | ADMIN_API_KEY |
| GET | `/admin/orders.csv` | Exportar CSV pedidos | ADMIN_API_KEY |
| GET | `/admin/funnel` | Embudo de compra | ADMIN_API_KEY |
| GET | `/admin` | Tablero interno con sesión segura | Usuario y clave |

## Despliegue en Mesi

1. Subir código a Mesi vía rsync o FTP
2. Instalar dependencias: `pip install -r requirements.txt`
3. Configurar `.env` con valores reales
4. Ejecutar migraciones: `alembic upgrade head`
5. Iniciar servicio: `systemctl start diptokill-api`
6. Configurar nginx como reverse proxy (ver docs/)