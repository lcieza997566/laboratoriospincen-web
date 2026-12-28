# Laboratorios Pincen — Web + E-commerce

Sitio institucional y e-commerce de **Laboratorios Pincen S.A.** — empresa de base tecnológica dedicada a la fabricación del Biolarvicida **DiptoKill-Bt®** (*Bacillus thuringiensis israelensis*), investigación en epigenética y asesoría en IP.

## 🏗️ Arquitectura (Todo en Vercel)

| Componente | Tecnología | Dónde se hostea |
|------------|------------|-----------------|
| Frontend institucional | Astro 4 (SSG) | Vercel Static |
| API | FastAPI (Serverless Python) | Vercel Serverless Functions |
| Base de datos | PostgreSQL | Vercel Postgres |
| Pagos | Mercado Pago Checkout Pro | Externo |
| Despliegue | Git push → Vercel | Automático |

## 📁 Estructura del repositorio

```
laboratoriospincen-web/
├── apps/web/           # Astro (sitio institucional + frontend e-commerce)
├── api/                # Funciones serverless de Python (Vercel)
│   ├── health.py       # GET /api/health
│   ├── catalog.py      # GET /api/catalog
│   ├── quote.py        # POST /api/quote
│   ├── orders.py       # POST /api/orders
│   ├── order.py        # GET /api/order?code=
│   ├── mercadopago.py  # POST /api/mercadopago (webhook)
│   ├── db.py           # Conexión a PostgreSQL
│   └── requirements.txt
├── vercel.json         # Configuración de despliegue en Vercel
├── vercel.env.example  # Variables de entorno para Vercel
├── docker-compose.yml  # Desarrollo local (PostgreSQL, pgAdmin, Plausible)
├── docs/               # Documentación (01-07)
├── scripts/            # Scripts de utilidad (verificar_deploy.sh)
└── content/            # Contenido CMS (Markdown/MDX + JSON de productos)
```

## 🚀 Despliegue en Vercel

Ver [docs/06_DESPLIEGUE_VERCEL.md](docs/06_DESPLIEGUE_VERCEL.md) para la guía completa paso a paso.

### Resumen rápido:
1. Conectar repo `lcieza997566/laboratoriospincen-web` a Vercel
2. Root Directory: `apps/web`, Build: `npm run build`, Output: `dist`
3. Crear Vercel Postgres (`diptokill-db`)
4. Agregar variables de entorno (ver `vercel.env.example`)
5. Agregar dominios en Settings → Domains
6. Configurar CNAME en panel de Mesi (panel.com.ar)

## 🌐 Dominios

| Dominio | Propósito | DNS |
|---------|-----------|-----|
| `institucional.laboratoriospincen.com.ar` | Sitio principal | CNAME → Vercel |
| `www.laboratoriospincen.com.ar` | Sitio principal (www) | CNAME → Vercel |
| `diptokill-bt.com.ar` | Dominio raíz | CNAME → Vercel |
| `ventas.diptokill-bt.com.ar` | E-commerce | CNAME → Vercel |
| `renova.diptokill-bt.com.ar` | RenovaCode Therapeutics | CNAME → Vercel |

## 🔑 Variables de entorno en Vercel

Ver `vercel.env.example` para la lista completa.

Variables críticas:
- `APP_API_KEY` — Clave para autenticar llamadas al `/api/*`
- `DATABASE_URL` — Conexión a Vercel Postgres
- `MP_ACCESS_TOKEN` — Token de Mercado Pago
- `MP_WEBHOOK_SECRET` — Secret para validar webhooks de MP
- `WHATSAPP_NUMBER` — `5491171102222`
- `COMPANY_NAME` — `Laboratorios Pincen S.A.`
- `COMPANY_CUIT` — `30-70923985-2`

## 🧪 Verificación del despliegue

```bash
# Health check
curl https://institucional.laboratoriospincen.com.ar/api/health

# Catálogo (requiere API key)
curl -H "X-API-Key: e4a6868bd5bebf4fdfec501058b645162c7b840a6d7b3a5d9fafbddf8a3286bf" \
  https://institucional.laboratoriospincen.com.ar/api/catalog

# Script de verificación completo
./scripts/verificar_deploy.sh https://institucional.laboratoriospincen.com.ar
```

## 📱 App Android (DiptoKill-Cuidémonos)

El código de la app está en el repositorio separado:
`https://github.com/lcieza997566/DiptoKill-Cuidemonos`

Ver [docs/04_APP_ANDROID.md](docs/04_APP_ANDROID.md) y [docs/05_PLAY_CONSOLE.md](docs/05_PLAY_CONSOLE.md).

## 📋 Plan de trabajo

Ver [docs/07_PLAN_TRABAJO_DETALLADO.md](docs/07_PLAN_TRABAJO_DETALLADO.md) para el cronograma de las 4 fases:
1. Sitio online en Vercel
2. E-commerce B2C
3. Mejoras estéticas y funcionales
4. App en Play Store + vínculo RenovaCode

## 🔗 Enlaces asociados

- GitHub: https://github.com/lcieza997566/laboratoriospincen-web
- App Android: https://github.com/lcieza997566/DiptoKill-Cuidemonos
- RenovaCode Therapeutics: https://renovacodetherapeutics.com
- Panel hosting Mesi: https://panel.com.ar

## 📄 Licencia

MIT License.