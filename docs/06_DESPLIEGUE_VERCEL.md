# Despliegue en Vercel — Laboratorios Pincen

## Arquitectura actual

Vercel publica solo el sitio estático. La API y el archivo SQLite persistente se ejecutan en Railway:

| Componente | Dónde se hostea | Tecnología |
|------------|-----------------|------------|
| Frontend institucional | Vercel Static | Astro (SSG) |
| API | Railway | FastAPI |
| Base de datos | Railway Volume | SQLite |
| DNS | Mesi | CNAME a Vercel |

## Paso 1: Crear el proyecto en Vercel

1. Entrá a [vercel.com](https://vercel.com) e iniciá sesión
2. **Add New → Project**
3. Importá el repo: `lcieza997566/laboratoriospincen-web`
4. Mantener el directorio raíz del repositorio como **Root Directory**. El proyecto usa npm workspaces y el `vercel.json` del repositorio ya define build y salida.
5. Verificar esta configuración en **Settings → Build and Deployment**:
   - **Install Command:** `npm ci`
   - **Build Command:** `npm run build --workspace=apps/web`
   - **Output Directory:** `apps/web/dist`
   - **Node.js Version:** 22.x o superior (el proyecto requiere Node `>=22.23.4`)
6. Click **Deploy**. Si el proyecto ya existe, aplicar la configuración y volver a desplegar.

No configurar `apps/web` como Root Directory: el workspace raíz contiene el `package.json` que el comando de build necesita. Vercel no hospeda la API ni la base de datos en esta arquitectura.

## Paso 2: Variables de entorno del sitio

En **Settings → Environment Variables**, configurar:

| Variable | Valor | Entorno |
|----------|-------|---------|
| `PUBLIC_SITE_URL` | `https://institucional.laboratoriospincen.com.ar` | Production, Preview |
| `PUBLIC_API_URL` | `https://diptokill-api-production.up.railway.app/v1` | Production, Preview |
| `PUBLIC_APP_API_KEY` | Clave de API de uso público (nunca una clave admin) | Production, Preview |
| `PUBLIC_WHATSAPP_NUMBER` | Número comercial sin `+` | Production, Preview |
| `PUBLIC_COMPANY_NAME` | `Laboratorios Pincen S.A.` | Production, Preview |
| `PUBLIC_COMPANY_CUIT` | CUIT de la empresa | Production, Preview |

Las variables `PUBLIC_*` se incluyen en el código que recibe el navegador. No guardar credenciales privadas como `APP_API_KEY`, `ADMIN_API_KEY` o tokens de Mercado Pago con ese prefijo.
La autenticación actual del API expone `PUBLIC_APP_API_KEY` al navegador; debe tratarse como una clave pública y no como un secreto. No reutilizarla como clave administrativa.

## Paso 3: Dominio de staging

El dominio de pruebas es `institucional.laboratoriospincen.com.ar`. Asociarlo al proyecto nuevo solo después de comprobar que un deploy de Preview quedó **Ready** y sirve todas las rutas. Hoy el dominio está asignado a otro proyecto de Vercel; no quitarlo de ese proyecto hasta tener listo el cambio. No asignar todavía los dominios principales.

## Paso 4: Verificación

```bash
# Instalación reproducible, audit y build desde la raíz del repositorio
npm ci
npm audit
npm run build --workspace=apps/web

# API desplegada en Railway
curl https://diptokill-api-production.up.railway.app/health

# Sitio desplegado
curl -I https://institucional.laboratoriospincen.com.ar
```

Las páginas legales y el health check de la API se sirven desde Railway bajo `/privacidad`, `/eliminar-datos` y `/health`; no bajo `/api/*` en el dominio del sitio.