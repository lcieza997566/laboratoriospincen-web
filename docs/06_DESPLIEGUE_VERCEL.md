# Despliegue en Vercel — Laboratorios Pincen

## Arquitectura

Todo el ecosistema corre en Vercel:

| Componente | Dónde se hostea | Tecnología |
|------------|-----------------|------------|
| Frontend institucional | Vercel Static | Astro (SSG) |
| API | Vercel Serverless Functions | Python (FastAPI adaptado) |
| Base de datos | Vercel Postgres | PostgreSQL gestionado |
| Dominios | Mesi (DNS) + Vercel | CNAME apuntando a Vercel |

## Paso 1: Crear el proyecto en Vercel

1. Entrá a [vercel.com](https://vercel.com) e iniciá sesión
2. **Add New → Project**
3. Importá el repo: `lcieza997566/laboratoriospincen-web`
4. Configuración:
   - **Framework Preset:** Astro
   - **Root Directory:** `apps/web`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
   - **Install Command:** `npm install`
5. Click **Deploy**

## Paso 2: Crear la base de datos

1. En el dashboard de Vercel, ir a **Storage** (menú izquierdo)
2. **Create Database → Postgres**
3. Nombre: `diptokill-db`
4. Esperá a que se provisione
5. Copiá la `DATABASE_URL` que te muestra Vercel

## Paso 3: Variables de entorno

En **Settings → Environment Variables**, agregá una por una:

| Variable | Valor | Entorno |
|----------|-------|---------|
| `APP_API_KEY` | `e4a6868bd5bebf4fdfec501058b645162c7b840a6d7b3a5d9fafbddf8a3286bf` | Production |
| `DATABASE_URL` | (de Vercel Postgres) | Production |
| `MP_ACCESS_TOKEN` | (tu token de Mercado Pago) | Production |
| `MP_WEBHOOK_SECRET` | (tu webhook secret de MP) | Production |
| `WHATSAPP_NUMBER` | `5491171102222` | Production |
| `COMPANY_NAME` | `Laboratorios Pincen S.A.` | Production |
| `COMPANY_CUIT` | `30-70923985-2` | Production |
| `PAYMENT_ALIAS` | (tu alias de Mercado Pago) | Production |
| `PUBLIC_BASE_URL` | `https://institucional.laboratoriospincen.com.ar` | Production |

Después de agregar cada variable, click **Save** y luego **Redeploy** si te lo pide.

## Paso 4: Configurar dominios

En **Settings → Domains**, agregá uno por uno:

- `institucional.laboratoriospincen.com.ar`
- `www.laboratoriospincen.com.ar`
- `diptokill-bt.com.ar`
- `ventas.diptokill-bt.com.ar`
- `renova.diptokill-bt.com.ar`

Para cada dominio, Vercel te dará un valor CNAME. Agregalo en el panel de DNS de Mesi (panel.com.ar):

| Tipo | Nombre | Valor |
|------|--------|-------|
| CNAME | `institucional` | (valor de Vercel) |
| CNAME | `www` | (valor de Vercel) |
| CNAME | `ventas` | (valor de Vercel) |
| CNAME | `renova` | (valor de Vercel) |

## Paso 5: Verificar el deploy

```bash
# Sitio principal
curl -I https://institucional.laboratoriospincen.com.ar

# Health check de la API
curl https://institucional.laboratoriospincen.com.ar/api/health

# Catálogo de productos
curl -H "X-API-Key: e4a6868bd5bebf4fdfec501058b645162c7b840a6d7b3a5d9fafbddf8a3286bf" \
  https://institucional.laboratoriospincen.com.ar/api/catalog
```

## Paso 6: Migración de la base de datos

Las funciones serverless crean las tablas automáticamente al recibir el primer pedido. Si querés inicializar la base de datos manualmente, podés hacer un request POST a `/api/orders` con datos de prueba, o conectarte directamente a Vercel Postgres desde tu cliente SQL preferido usando la `DATABASE_URL`.

## Estructura de rutas

| Ruta | Destino |
|------|---------|
| `/` | Frontend Astro (sitio institucional) |
| `/es/`, `/pt/` | Versiones en español y portugués |
| `/api/health` | Health check |
| `/api/catalog` | Catálogo de productos (requiere X-API-Key) |
| `/api/quote` | Cotizar carrito (requiere X-API-Key, POST) |
| `/api/orders` | Crear pedido (requiere X-API-Key, POST) |
| `/api/order?code=DK-XXXX` | Ver pedido (requiere X-API-Key + X-Order-Token) |
| `/api/mercadopago` | Webhook de Mercado Pago |

## Solución de problemas comunes

| Problema | Solución |
|----------|----------|
| 404 en `/api/health` | Verificá que Root Directory sea `apps/web` y Output Directory sea `dist` |
| 404 en sitio principal | Verificá que el dominio esté agregado en Settings → Domains |
| Error de base de datos | Verificá que `DATABASE_URL` esté configurado y que sea de Vercel Postgres |
| Webhook de MP no recibe | Verificá que `MP_WEBHOOK_SECRET` esté configurado y que el webhook en Mercado Pago apunte a `https://institucional.laboratoriospincen.com.ar/api/mercadopago` |