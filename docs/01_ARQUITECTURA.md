# Arquitectura del sitio web y e-commerce

## Visión general

El ecosistema digital de Laboratorios Pincen S.A. consta de:

1. **Sitio institucional** (Astro + Tailwind): páginas estáticas sobre la empresa, productos, investigación y facilities.
2. **E-commerce** (FastAPI backend + Astro frontend): catálogo, cotizaciones, pedidos, pagos con Mercado Pago.
3. **App Android** (Kotlin): `DiptoKill-Cuidemonos` — en evaluación en Play Console.
4. **Páginas legales** (HTML servidas por FastAPI): privacidad y eliminación de datos para Play Store.
5. **RenovaCode Therapeutics** (WordPress, subdominio): sitio del socio estratégico Marcos Arrut.

## Stack tecnológico

| Capa | Tecnología | Justificación |
|------|------------|---------------|
| Sitio web | Astro 4 (SSG) | HTML estático rápido, bajo costo en Mesi, islas interactivas solo donde hace falta |
| Estilos | Tailwind CSS | Utility-first, design system consistente, purge automático |
| Interactividad | Preact | Ligero, compatible con React, islands en Astro |
| Backend | FastAPI + SQLAlchemy | Ya conocido, robusto, fácil de mantener por un perfil técnico/científico |
| Base de datos | PostgreSQL (en Mesi) | Escalable, con Alembic para migraciones |
| CMS | Astro Content Collections | Markdown/MDX + JSON, sin BD extra, deploy por Git |
| Pagos | Mercado Pago Checkout Pro | Ya integrado en el backend original |
| Despliegue | GitHub Actions → rsync a Mesi | Simple, barato, rollback fácil con git |

## Estructura de URLs

```
https://www.laboratoriospincen.com.ar/
├── /                     → Inicio (Astro)
├── /lineas-de-investigacion/ → Líneas de investigación (Astro)
├── /diptokill-bt/        → Producto DiptoKill-BT (Astro)
├── /sobre-nosotros/      → Sobre nosotros (Astro)
├── /aging/               → Investigación en epigenética (Astro)
├── /facilities/          → Instalaciones (Astro)
├── /pt/                  → Versión en portugués (Astro, i18n)
├── /ventas/              → E-commerce (FastAPI frontend + backend)
├── /api/                 → API FastAPI (documentación /docs)
├── /privacidad           → Política de privacidad (servida por FastAPI)
├── /eliminar-datos       → Eliminación de datos (servida por FastAPI)
└── /admin/               → Panel de administración (FastAPI, protegido)
```

## Despliegue

El sitio se despliega como archivos estáticos (`dist/`) a Mesi vía rsync. La API FastAPI se ejecuta como servicio systemd en el mismo servidor Mesi, con nginx como reverse proxy.

```
Usuario → nginx (puerto 443) → archivos estáticos (/dist/)
                              → proxy /api/ → gunicorn+uvicorn (puerto 8000)
                              → proxy /webhooks/mercadopago → gunicorn+uvicorn
```

## Seguridad

- HSTS + CSP headers en nginx
- Variables de entorno en `.env` (no commitear)
- APP_API_KEY y ADMIN_API_KEY para proteger endpoints
- Webhook de Mercado Pago con verificación de firma
- HTTPS obligatorio (Let's Encrypt via Mesi panel)
- Supresión de datos (Ley 25.326) en `/admin/orders/{code}/anonymize`