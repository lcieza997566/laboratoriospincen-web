# Laboratorios Pincen — Web + E-commerce

Sitio institucional y e-commerce de **Laboratorios Pincen S.A.** — empresa de base tecnológica dedicada a la fabricación del Biolarvicida **DiptoKill-Bt®** (*Bacillus thuringiensis israelensis*), investigación en epigenética y asesoría en IP.

## Estructura del repositorio (monorepo)

```
laboratoriospincen-web/
├── apps/
│   ├── web/           # Astro + Tailwind (sitio institucional + e-commerce frontend)
│   └── api/           # FastAPI (backend: catálogo, cotizaciones, pedidos, Mercado Pago)
├── packages/
│   ├── ui/            # Componentes compartidos (Preact/React)
│   └── config/        # Configuración compartida (Tailwind, ESLint, TypeScript)
├── content/           # Contenido CMS (Markdown/MDX + JSON de productos)
├── .github/workflows/ # CI/CD (GitHub Actions → deploy a Mesi vía rsync)
├── docs/              # Documentación (despliegue, app Android, Play Console)
└── docker-compose.yml # Servicios de desarrollo (PostgreSQL, pgAdmin, Plausible)
```

## Stack

| Capa | Tecnología |
|------|------------|
| Sitio web | **Astro 4** (SSG estático) + Tailwind CSS |
| Interactividad | **Preact** (islands: carrito, checkout) |
| Estilos | Tailwind CSS + @tailwindcss/typography |
| Backend | **FastAPI** (Python) + SQLAlchemy + PostgreSQL |
| CMS | Astro Content Collections (Markdown/MDX + JSON) |
| Despliegue | GitHub Actions → rsync a Mesi (panel.com.ar) |
| Pagos | Mercado Pago (Checkout Pro + webhooks) |
| WhatsApp | `wa.me` para checkout alternativo y contacto |

## Requisitos previos

- Node.js >= 20
- Python >= 3.12
- Docker + Docker Compose (opcional, para desarrollo local con PostgreSQL)
- Acceso al panel de Mesi (panel.com.ar) con credenciales de SSH/FTP

## Instalación local

```bash
# Clonar el repositorio
git clone https://github.com/lcieza997566/laboratoriospincen-web.git
cd laboratoriospincen-web

# Instalar dependencias de Node
npm install

# Instalar dependencias de Python (API)
cd apps/api
pip install -r requirements.txt
cd ..

# Copiar variables de entorno
cp apps/api/.env.example apps/api/.env
# Editar apps/api/.env con tus valores reales

# Levantar servicios de desarrollo (PostgreSQL, pgAdmin, Plausible)
docker-compose up -d

# Ejecutar el sitio web en desarrollo
npm run dev:web

# Ejecutar la API en desarrollo
npm run dev:api
```

## Scripts disponibles

```bash
# Desarrollo
npm run dev:web        # Astro dev server (puerto 4321)
npm run dev:api        # FastAPI dev server (puerto 8000)

# Build
npm run build:web      # Astro build estático (dist/)

# Lint y formato
npm run lint           # ESLint + Astro check
npm run format         # Prettier

# Base de datos (API)
npm run db:migrate     # Alembic revision + migrate
npm run db:upgrade     # Alembic upgrade head
npm run db:downgrade   # Alembic downgrade -1
```

## Despliegue a Mesi

1. Configurar secrets en GitHub Settings > Secrets and variables > Actions:
   - `MESI_HOST` — host del servidor Mesi
   - `MESI_USER` — usuario SSH
   - `MESI_SSH_KEY` — clave privada SSH
   - `MESI_REMOTE_PATH` — ruta remota del sitio web (ej: `/home/usuario/public_html/laboratoriospincen-site/`)
   - `MESI_API_REMOTE_PATH` — ruta remota de la API
   - `PUBLIC_API_URL`, `PUBLIC_APP_API_KEY`, etc.

2. Hacer `push` a `main` → GitHub Actions build + deploy automático.

## App Android (DiptoKill-Cuidémonos)

El código de la app está en el repositorio separado:
`https://github.com/lcieza997566/DiptoKill-Cuidemonos`

Documentación para generar APK/AAB firmado: `apps/api/backend/docs/07_GENERAR_EL_APK.md`

## Enlaces asociados

- Web institucional: https://www.laboratoriospincen.com.ar
- E-commerce: /ventas (FastAPI backend)
- App Play Console: DiptoKill-Cuidémonos (en evaluación)
- RenovaCode Therapeutics: https://renova.laboratoriospincen.com.ar
- Panel hosting: https://panel.com.ar (Mesi)
- GitHub: https://github.com/lcieza997566

## Licencia

MIT License — ver archivo LICENSE (por agregar).