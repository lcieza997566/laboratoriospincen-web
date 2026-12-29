# Despliegue de la API en Railway (o Render)

La API de FastAPI se desplega por separado del frontend. Esto permite usar Python nativo con PostgreSQL gestionado.

## Opción A: Railway.app (recomendado)

### Paso 1: Crear la base de datos
1. Entrá a [railway.app](https://railway.app) e iniciá sesión con GitHub
2. Click en **New Project** → **Provision PostgreSQL**
3. Esperá a que se cree la base de datos
4. En la pestaña **Connect**, copiá la `DATABASE_URL` (se ve como `postgresql://postgres:xxx@xxx.railway.app:5432/railway`)

### Paso 2: Desplegar la API
1. Click en **New Project** → **Deploy from GitHub repo**
2. Seleccioná el repositorio `lcieza997566/laboratoriospincen-web`
3. En **Root Directory**, seleccioná `api`
4. Railway detectará automáticamente el `Dockerfile` y el `Procfile`
5. En **Variables de entorno**, agregá:

| Variable | Valor |
|----------|-------|
| `DATABASE_URL` | (de la base de datos PostgreSQL) |
| `APP_API_KEY` | `e4a6868bd5bebf4fdfec501058b645162c7b840a6d7b3a5d9fafbddf8a3286bf` |
| `ADMIN_API_KEY` | (generá una clave aleatoria con `openssl rand -hex 32`) |
| `MP_ACCESS_TOKEN` | (tu token de Mercado Pago) |
| `MP_WEBHOOK_SECRET` | (tu webhook secret de MP) |
| `WHATSAPP_NUMBER` | `5491171102222` |
| `COMPANY_NAME` | `Laboratorios Pincen S.A.` |
| `COMPANY_CUIT` | `30-70923985-2` |
| `PAYMENT_ALIAS` | (tu alias de Mercado Pago) |
| `PUBLIC_BASE_URL` | `https://tu-api.up.railway.app` |

6. Click en **Deploy**

### Paso 3: Obtener la URL de la API
7. En el dashboard de Railway, la URL de tu API será algo como: `https://diptokill-api-xxxx.up.railway.app`
8. Copiá esta URL

### Paso 4: Configurar el frontend en Vercel
9. En Vercel: **Settings → Environment Variables**
10. Actualizá `PUBLIC_API_URL` con la URL de Railway: `https://tu-api.up.railway.app`
11. Click en **Save** y luego **Redeploy**

---

## Opción B: Render.com

### Paso 1: Base de datos
1. En [render.com](https://render.com), creá una **PostgreSQL** database
2. Copiá la `Internal Database URL`

### Paso 2: Web Service
1. Creá un **Web Service** conectando el repo `lcieza997566/laboratoriospincen-web`
2. **Root Directory:** `api`
3. **Runtime:** Python 3
4. **Build Command:** `pip install -r requirements.txt`
5. **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. Agregá las mismas variables de entorno que en Railway

---

## Endpoints de la API (una vez desplegada)

| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| GET | `/health` | Estado de la API | No |
| GET | `/api/health` | Estado de la API (alias) | No |
| GET | `/v1/catalog` | Catálogo de productos | X-API-Key |
| GET | `/api/v1/catalog` | Catálogo (alias) | X-API-Key |
| POST | `/v1/quote` | Cotizar carrito | X-API-Key |
| POST | `/api/v1/quote` | Cotizar (alias) | X-API-Key |
| POST | `/v1/orders` | Crear pedido | X-API-Key |
| POST | `/api/v1/orders` | Crear pedido (alias) | X-API-Key |
| GET | `/v1/orders/{code}` | Ver pedido | X-API-Key + X-Order-Token |
| GET | `/v1/privacy` | Política de privacidad | No |
| GET | `/api/v1/privacy` | Privacidad (alias) | No |
| GET | `/privacidad` | Página HTML privacidad | No |
| GET | `/eliminar-datos` | Página HTML eliminación datos | No |
| GET | `/admin/orders` | Listar pedidos | X-Admin-Key |
| GET | `/api/admin/orders` | Listar pedidos (alias) | X-Admin-Key |

---

## Verificación

```bash
# Health check
curl https://tu-api.up.railway.app/health

# Catálogo
curl -H "X-API-Key: TU_API_KEY" \
  https://tu-api.up.railway.app/v1/catalog

# Desde el frontend (Vercel)
curl https://institucional.laboratoriospincen.com.ar/api/health
```

---

## Solución de problemas

| Problema | Solución |
|----------|----------|
| 404 en `/health` | Verificá que el `Dockerfile` y `Procfile` estén en la carpeta `api/` |
| Error de base de datos | Verificá que `DATABASE_URL` esté configurado correctamente |
| CORS error | La API ya incluye CORS para los dominios de Vercel |
| Webhook de MP no recibe | Configurá en Mercado Pago el webhook URL: `https://tu-api.up.railway.app/api/mercadopago` |
