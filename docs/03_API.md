# Referencia de la API — DiptoKill Backend

Base URL: `https://www.laboratoriospincen.com.ar/api`

## Autenticación

Algunos endpoints requieren cabeceras personalizadas:

| Cabecera | Valor | Descripción |
|----------|-------|-------------|
| `X-API-Key` | `APP_API_KEY` | Para endpoints públicos del catálogo y pedidos |
| `X-Admin-Key` | `ADMIN_API_KEY` | Para endpoints de administración |
| `X-Order-Token` | `access_token` | Para ver o modificar un pedido propio |

## Endpoints

### Salud y configuración

**`GET /health`**

Devuelve el estado de la API y qué variables de entorno están configuradas.

Respuesta:
```json
{
  "status": "ok",
  "env_file_found": true,
  "app_api_key_set": true,
  "admin_api_key_set": true,
  "whatsapp_number_set": true,
  "mercadopago_token_set": true,
  "mercadopago_webhook_secret_set": true,
  "public_base_url_https": true,
  "email_notifications": false
}
```

### Catálogo

**`GET /v1/catalog`** (requiere `X-API-Key`)

Devuelve el catálogo de productos, provincias argentinas y configuración de envío.

Respuesta:
```json
{
  "show_list_price": true,
  "free_shipping_over": 15000,
  "shipping": 2500,
  "transfer_discount_pct": 10,
  "products": [
    {
      "id": "diptokill-bt-30cc",
      "name": "DiptoKill-Bt® Gotero 30 cc",
      "price": 8500,
      "list_price": 9500,
      "category": "biolarvicidas",
      "stock": 500,
      "active": true
    }
  ],
  "provinces": ["Buenos Aires", "Capital Federal", "Catamarca", "..."]
}
```

### Cotización

**`POST /v1/quote`** (requiere `X-API-Key`)

Body:
```json
{
  "items": [
    {"product_id": "diptokill-bt-30cc", "quantity": 2}
  ],
  "shipping_method": "caba_gba",
  "payment_method": "transferencia"
}
```

Respuesta:
```json
{
  "lines": [
    {"product_id": "diptokill-bt-30cc", "name": "DiptoKill-Bt® Gotero 30 cc", "unit_price": 8500, "quantity": 2, "total": 17000}
  ],
  "subtotal": 17000,
  "shipping": 0,
  "transfer_discount": 1700,
  "total": 15300,
  "free_shipping": true,
  "bottles": 2,
  "free_shipping_over": 15000
}
```

### Crear pedido

**`POST /v1/orders`** (requiere `X-API-Key`)

Body:
```json
{
  "customer": {
    "first_names": "Juan",
    "last_names": "Pérez",
    "age": 30,
    "email": "juan@example.com",
    "phone": "+5491122334455"
  },
  "address": {
    "street": "Calle Falsa 123",
    "city": "Ranelagh",
    "province": "Buenos Aires",
    "postal_code": "B1886BXE"
  },
  "items": [
    {"product_id": "diptokill-bt-30cc", "quantity": 1}
  ],
  "shipping_method": "caba_gba",
  "payment_method": "transferencia",
  "privacy_accepted": true,
  "reminders_opt_in": false
}
```

Respuesta (201):
```json
{
  "code": "DK-A1B2C3D4",
  "status": "nuevo",
  "total": 8500,
  "subtotal": 8500,
  "shipping": 2500,
  "transfer_discount": 850,
  "payment_method": "transferencia",
  "items": [{"name": "DiptoKill-Bt® Gotero 30 cc", "quantity": 1, "unit_price": 8500}],
  "tracking_code": null,
  "created_at": "2026-12-24T10:00:00",
  "payment": {
    "method": "transferencia",
    "alias": "tu_alias_mercadopago",
    "holder": "Laboratorios Pincen S.A.",
    "amount": 8500,
    "reference": "DK-A1B2C3D4"
  },
  "whatsapp_url": "https://wa.me/5491171102222?text=...",
  "access_token": "token_secreto_para_ver_pedido"
}
```

### Ver pedido

**`GET /v1/orders/{code}`** (requiere `X-API-Key` + `X-Order-Token`)

### Páginas legales (Play Store)

- `GET /privacidad` — Política de privacidad en HTML
- `GET /eliminar-datos` — Página de eliminación de datos en HTML
- `GET /legal.css` — CSS de las páginas legales

### Panel de administración (requiere `X-Admin-Key`)

- `GET /admin/orders` — Listar pedidos (filtro opcional `?status=pagado`)
- `GET /admin/orders.csv` — Exportar CSV para Correo Argentino
- `POST /admin/orders/{code}/status` — Cambiar estado de un pedido
- `POST /admin/orders/{code}/anonymize` — Supresión de datos (Ley 25.326)
- `GET /admin/funnel` — Embudo de compra (métricas)

### Webhooks

**`POST /webhooks/mercadopago`** — Recibe notificaciones de pago de Mercado Pago. Valida firma y actualiza estado del pedido.

### Páginas de retorno de pago

- `GET /pago/exito?pedido=CODIGO` — Pago exitoso
- `GET /pago/pendiente?pedido=CODIGO` — Pago pendiente
- `GET /pago/error?pedido=CODIGO` — Error en el pago

## Códigos de estado de pedido

| Estado | Descripción |
|--------|-------------|
| `nuevo` | Pedido creado, pendiente de pago |
| `pago_pendiente` | Esperando confirmación de pago |
| `pagado` | Pago confirmado |
| `en_preparacion` | Pedido siendo preparado |
| `despachado` | Pedido enviado |
| `entregado` | Pedido entregado al cliente |
| `cancelado` | Pedido cancelado |
| `anulado` | Pedido anulado |

## Migraciones (Alembic)

```bash
# Crear nueva migración
alembic revision --autogenerate -m "descripcion_cambios"

# Aplicar migraciones
alembic upgrade head

# Revertir última migración
alembic downgrade -1
```