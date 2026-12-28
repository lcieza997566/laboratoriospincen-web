# Plan de Trabajo Detallado — Laboratorios Pincen

Objetivos originales:
1. Mejoras estéticas y funcionales del sitio web
2. E-commerce robusto (ventas directas B2C)
3. App Android en producción (Play Store)
4. Vínculo con RenovaCode Therapeutics

---

## FASE 1: Sitio online en Vercel (Semana 1) ⚡ *Hacer ya*

### 1.1 Desplegar en Vercel
- [ ] Conectar repo `lcieza997566/laboratoriospincen-web` a Vercel
- [ ] Configurar Root Directory: `apps/web`
- [ ] Configurar Build Command: `npm run build`
- [ ] Configurar Output Directory: `dist`
- [ ] Crear Vercel Postgres (`diptokill-db`)
- [ ] Agregar variables de entorno (ver `vercel.env.example`)
- [ ] Agregar dominios: `institucional.laboratoriospincen.com.ar`, `www.laboratoriospincen.com.ar`, `diptokill-bt.com.ar`
- [ ] Configurar CNAME en panel de Mesi para cada dominio
- [ ] Verificar: `curl https://institucional.laboratoriospincen.com.ar/api/health`

### 1.2 Contenido inicial
- [ ] Página de inicio (Hero, 3 pilares, CTA)
- [ ] Página DiptoKill-BT (producto, marbete, cómo usar)
- [ ] Página Sobre Nosotros (historia, planta, certificaciones)
- [ ] Página Aging / Epigenética (ICER, investigación)
- [ ] Página Facilities (instalaciones, bioterio, fermentación)
- [ ] Página Líneas de Investigación (DiptoKill, Aging, Bioterio, RenovaCode)
- [ ] Versión en portugués (`/pt/`)
- [ ] SEO: JSON-LD, sitemap.xml, robots.txt, Open Graph

---

## FASE 2: E-commerce B2C (Semanas 2-4)

### 2.1 Catálogo y cotización
- [ ] Catálogo de productos en Vercel (`/api/catalog`)
- [ ] Endpoint de cotización (`/api/quote`) funcionando
- [ ] Carrito persistente en el frontend (localStorage o backend)
- [ ] Página de tienda (`/ventas/` o subdominio `ventas.diptokill-bt.com.ar`)

### 2.2 Proceso de compra
- [ ] Formulario de pedido (datos del cliente, dirección, productos)
- [ ] Validación de mayoría de edad (18+)
- [ ] Aceptación de términos y privacidad
- [ ] Generación de código de pedido (DK-XXXXXX)
- [ ] Email de confirmación (placeholder o SMTP real)
- [ ] URL de WhatsApp para contacto post-pedido

### 2.3 Pagos con Mercado Pago
- [ ] Configurar `MP_ACCESS_TOKEN` y `MP_WEBHOOK_SECRET` en Vercel
- [ ] Endpoint de checkout (`/api/orders` con `payment_method=mercadopago`)
- [ ] Webhook de Mercado Pago (`/api/mercadopago`)
- [ ] Páginas de retorno: éxito, pendiente, error
- [ ] Panel de administración de pedidos (ver estado, cambiar estado, anonimizar datos)

### 2.4 Gestión de pedidos
- [ ] Listar pedidos (`/api/admin/orders` con `X-Admin-Key`)
- [ ] Cambiar estado de pedido (nuevo → pagado → despachado → entregado)
- [ ] Exportar CSV para Correo Argentino
- [ ] Supresión de datos (Ley 25.326) — derecho al olvido

---

## FASE 3: Mejoras estéticas y funcionales (Semanas 3-5)

### 3.1 Diseño visual
- [ ] Design System con Tailwind CSS (colores, tipografía, espaciado)
- [ ] Componentes reutilizables (Button, Card, Form, Badge, Modal)
- [ ] Paleta de colores: verde primario (#16a34a), amarillo secundario, naranja acento
- [ ] Tipografía: Inter (cuerpo) + Plus Jakarta Sans (títulos)
- [ ] Imágenes optimizadas: WebP, lazy loading, `srcset`

### 3.2 Experiencia de usuario
- [ ] Menú responsivo (hamburguesa en mobile)
- [ ] Cambiador de idioma ES/PT
- [ ] Formularios con validación y mensajes de error
- **** Estados de carga y vacíos (empty states)
- [ ] Scroll suave, botón "volver arriba"
- **** Accesibilidad WCAG 2.1 AA (labels, contraste, focus visible, skip link)

### 3.3 Contenido y SEO
- [ ] Blog / Sección de novedades (papers, eventos, noticias)
- [ ] Fichas técnicas descargables (PDF)
- [ ] Tablero epidemiológico (embed o link al Boletín Epidemiológico)
- [ ] Sitemap.xml automático
- [ ] Google Search Console
- [ ] Plausible Analytics o Google Analytics (consent mode v2)

---

## FASE 4: App Android en Play Store (Semanas 4-6)

La app ya está en el repositorio `lcieza997566/DiptoKill-Cuidemonos`. Tareas pendientes:

### 4.1 Requisitos técnicos de Play Store
- [ ] Target SDK 34 (Android 14)
- [ ] Compile SDK 34
- [ ] 64-bit only (arm64-v8a)
- [ ] App Bundle firmado (.aab)
- [ ] Keystore y release.properties (gitignored)

### 4.2 Data Safety Form (crítico)
La app declara:
| Dato | Recopilado | Compartido | Propósito |
|------|-----------|------------|-----------|
| Nombre y apellidos | Sí | No (salvo envío) | Gestión de pedidos |
| Email | Sí | No (salvo envío) | Notificaciones |
| Teléfono/WhatsApp | Sí | Sí (Meta/WhatsApp) | Contacto y envío |
| Dirección | Sí | No (salvo logística) | Despacho |
| Edad | Sí | No | Verificar mayoría de edad |
| Datos de pago | No (MP los gestiona) | Sí (Mercado Pago) | Procesamiento |
| Datos de uso anónimos | Sí | No | Analítica interna |
| Ubicación | No | No | — |
| Contactos | No | No | — |
| Cámara/Micrófono | No | No | — |

### 4.3 Políticas obligatorias
- [ ] Política de Privacidad: `https://institucional.laboratoriospincen.com.ar/api/privacidad`
- [ ] Eliminación de datos: `https://institucional.laboratoriospincen.com.ar/api/eliminar-datos`
- [ ] Términos de Servicio: pendiente de crear

### 4.4 Flujo de publicación
1. Internal Testing (10-20 testers)
2. Closed Testing (grupo más amplio)
3. Open Testing
4. Production (lanzamiento público)

### 4.5 Mejoras funcionales de la app
- [ ] Crashlytics para reportes de errores
- [ ] Firebase Cloud Messaging (push notifications para recordatorios)
- [ ] Caché de catálogo para funcionar offline
- [ ] Automatización de versionado (versionCode desde git tags)

---

## FASE 5: Vínculo con RenovaCode Therapeutics (Semana 5-6)

### 5.1 Subdominio y redirección
- [ ] Configurar `renova.diptokill-bt.com.ar` en Vercel
- [ ] O mantener `renova.laboratoriospincen.com.ar` apuntando a `renovacodetherapeutics.com`
- [ ] Link desde el sitio institucional: "RenovaCode Therapeutics — Socio estratégico"

### 5.2 Contenido cruzado
- [ ] Página de RenovaCode en el sitio institucional (quiénes son, qué hacen)
- [ **** Link desde la página de Aging/Epigenética hacia RenovaCode
- [ ] Mención en el footer o sección de socios/partners

---

## FASE 6: Monitoreo y crecimiento (Continuo)

| Tarea | Frecuencia | Herramienta |
|-------|-----------|-------------|
| Revisar logs de la API | Semanal | Vercel Dashboard |
| Revisar pedidos y embudo de compra | Semanal | `/api/admin/funnel` |
| Actualizar catálogo de productos | Según necesidad | `apps/api/data/catalog.json` |
| Revisar reseñas de Play Store | Semanal | Play Console |
| Backup de base de datos | Automático | Vercel Postgres |
| Revisar analytics del sitio | Mensual | Plausible / GA4 |

---

## 📊 Checklist de pre-lanzamiento

- [ ] Sitio carga en < 3 segundos
- [ ] Todas las páginas tienen título y meta description
- [ ] Formularios funcionan y validan correctamente
- [ ] Carrito de compras persiste entre navegaciones
- [ ] Checkout por Mercado Pago funciona en sandbox
- [ ] Webhook de Mercado Pago recibe y procesa pagos
- [ ] Páginas legales (privacidad, eliminar-datos) accesibles
- [ ] App Android firmada y subida a Play Console Internal Testing
- [ ] Dominios configurados y con SSL activo
- [ ] Email de contacto funcionando (`info@laboratoriospincen.com.ar`)

---

## 💰 Costos estimados mensuales

| Servicio | Plan | Costo estimado |
|----------|------|----------------|
| Vercel (Hobby) | Gratis | $0 |
| Vercel Postgres | Hobby | $0 (hasta cierto límite) |
| Mercado Pago | Comisión por transacción | ~2.99% + fijo por venta |
| Dominio `.com.ar` | NIC.ar | ~ARS 3.000/año |
| **Total fijo mensual** | | **~$0** |

---

## 🗓️ Cronograma resumido

| Semana | Enfoque | Entregable clave |
|--------|---------|------------------|
| 1 | Deploy en Vercel + contenido base | Sitio online en `institucional.laboratoriospincen.com.ar` |
| 2-3 | E-commerce básico | Catálogo, cotización, formulario de pedido |
| 3-4 | Pagos Mercado Pago + admin | Checkout funcional, panel de pedidos |
| 3-5 | Mejoras estéticas | Design system, responsive, SEO |
| 4-6 | App Play Store | AAB firmado, Internal Testing |
| 5-6 | RenovaCode | Vínculo configurado |
| 6+ | Monitoreo y crecimiento | Métricas, backups, actualizaciones |