# Laboratorios Pincen — Web + E-commerce

Sitio institucional y e-commerce de **Laboratorios Pincen S.A.** — empresa de base tecnológica dedicada a la fabricación del Biolarvicida **DiptoKill-Bt®** (*Bacillus thuringiensis israelensis*), investigación en epigenética y asesoría en IP.

## 🏗️ Arquitectura (Híbrida: Vercel + Railway/Render)

| Componente | Tecnología | Dónde se hostea |
|------------|------------|-----------------|
| Frontend institucional | Astro 7 (SSG) | **Vercel** (Static) |
| API | FastAPI (Python) | **Railway** o **Render** (Serverless) |
| Base de datos | SQLite | Archivo dentro de un volumen persistente de Railway |
| Pagos | Mercado Pago Checkout Pro | Externo |
| Despliegue frontend | Git push → Vercel | Automático |
| Despliegue API | Git push → Railway/Render | Automático |

## 📁 Estructura del repositorio

```
laboratoriospincen-web/
├── apps/web/           # Astro (sitio institucional + frontend e-commerce)
├── apps/api/           # API FastAPI activa (desplegar en Railway)
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/            # Rutas, modelos, pagos y notificaciones
├── api/                # Implementación anterior; no usar para el servicio actual
├── vercel.json         # Configuración de despliegue en Vercel
├── package-lock.json   # Dependencias npm reproducibles y auditadas
├── vercel.env.example  # Variables de entorno para Vercel
├── docker-compose.yml  # Desarrollo local (PostgreSQL, pgAdmin, Plausible)
├── docs/               # Documentación (01-08)
├── scripts/            # Scripts de utilidad
└── README.md
```

## 🚀 Despliegue

### Frontend (Vercel)
Ver [docs/06_DESPLIEGUE_VERCEL.md](docs/06_DESPLIEGUE_VERCEL.md)

### API (Railway)
Ver [apps/api/README.md](apps/api/README.md) y [docs/08_DESPLIEGUE_API_RAILWAY.md](docs/08_DESPLIEGUE_API_RAILWAY.md)

## 🔑 Variables de entorno

### Vercel (Frontend)
Ver `vercel.env.example`

### Railway/Render (API)
Ver `api/.env.example`

## 🧪 Verificación

```bash
# Instalar exactamente las dependencias del lockfile
npm ci
npm audit
npm run build:web

# Health check de la API (en Railway/Render)
curl https://tu-api.up.railway.app/health

# Catálogo de productos
curl -H "X-API-Key: TU_API_KEY" \
  https://tu-api.up.railway.app/v1/catalog

# Sitio frontend (Vercel)
curl -I https://institucional.laboratoriospincen.com.ar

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