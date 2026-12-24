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

## Variables de entorno (.env)

Copiar `.env.example` a `.env` y completar:

```
# Base de datos
DATABASE_URL=postgresql+psycopg2://pincen:pincen_dev_change_me@localhost:5432/diptokill

# Seguridad
APP_API_KEY=tu_clave_api_secreta
ADMIN_API_KEY=tu_clave_admin_secreta

# Mercado Pago
MP_ACCESS_TOKEN=tu_access_token_de_mercadopago
MP_WEBHOOK_SECRET=tu_webhook_secret

# WhatsApp
WHATSAPP_NUMBER=5491171102222

# Empresa
COMPANY_NAME=Laboratorios Pincen S.A.
COMPANY_CUIT=30-70923985-2
PAYMENT_ALIAS=tu_alias_mercadopago

# URLs
PUBLIC_BASE_URL=https://www.laboratoriospincen.com.ar
PRIVACY_VERSION=1.0
```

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

## Despliegue en Mesi

1. Subir código a Mesi vía rsync o FTP
2. Instalar dependencias: `pip install -r requirements.txt`
3. Configurar `.env` con valores reales
4. Ejecutar migraciones: `alembic upgrade head`
5. Iniciar servicio: `systemctl start diptokill-api`
6. Configurar nginx como reverse proxy (ver docs/)