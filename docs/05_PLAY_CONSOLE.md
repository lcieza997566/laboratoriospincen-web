# Play Console — Checklist para publicación

La app **DiptoKill-Cuidémonos del Dengue** está en evaluación en Play Console. Este checklist ayuda a completar la revisión.

## 1. Contenido de la app

| Elemento | Estado | Notas |
|----------|--------|-------|
| Nombre de la app | ✅ | "DiptoKill-Cuidémonos del Dengue" |
| Paquete | ✅ | `ar.com.diptokill.cuidemonos` |
| Icono (512×512) | ✅ | En `store/icon-512.png` |
| Feature graphic (1024×500) | ✅ | En `store/feature-graphic-1024x500.png` |
| Screenshots | ✅ | En `store/screenshots/` |
| Descripción corta | ⏳ | Completar en Play Console |
| Descripción larga | ⏳ | Completar en Play Console |

## 2. Data Safety Form (crítico para revisión)

La app declara los siguientes datos. Debe ser **coherente** con `privacidad.html`:

| Tipo de dato | Recopilado? | Compartido? | Propósito |
|--------------|-------------|-------------|-----------|
| Nombre y apellidos | Sí | No (salvo envío) | Gestión de pedidos |
| Email | Sí | No (salvo envío) | Notificaciones |
| Teléfono / WhatsApp | Sí | Sí (Meta/WhatsApp) | Contacto y envío |
| Dirección de entrega | Sí | No (salvo logística) | Despacho de pedidos |
| Edad | Sí | No | Verificar mayoría de edad |
| Datos de pago | No (MP los gestiona) | Sí (Mercado Pago) | Procesamiento de pago |
| Datos de uso anónimos | Sí | No | Analítica interna |
| Ubicación | No | No | — |
| Contactos | No | No | — |
| Cámara / Micrófono | No | No | — |
| Archivos / Fotos | No | No | — |

**Importante:** No usar SDK de analítica de terceros (Firebase Analytics, Facebook SDK, etc.) a menos que se declare en Data Safety.

## 3. Políticas obligatorias

| Política | URL | Estado |
|----------|-----|--------|
| Política de Privacidad | `https://www.laboratoriospincen.com.ar/api/privacidad` | ✅ |
| Términos de Servicio | `https://www.laboratoriospincen.com.ar/terminos` | ⏳ Crear |
| Eliminación de datos | `https://www.laboratoriospincen.com.ar/api/eliminar-datos` | ✅ |

## 4. Requisitos técnicos

| Requisito | Versión mínima | Estado |
|-----------|---------------|--------|
| targetSdkVersion | 34 | ⏳ Actualizar |
| compileSdkVersion | 34 | ⏳ Actualizar |
| ABI | 64-bit only (arm64-v8a) | ⏳ Configurar |
| Formato | App Bundle (.aab) | ⏳ Generar |
| Firmado | Keystore propio | ⏳ Crear |

## 5. Flujo de publicación recomendado

```
Internal Testing (10-20 testers)
    ↓ (revisar crashes, Data Safety, privacidad)
Closed Testing (grupo más amplio)
    ↓ (validar compra completa con Mercado Pago)
Open Testing (abierto)
    ↓ (revisión final de Play Store)
Production (lanzamiento público)
```

## 6. Contacto para Play Console

- Desarrollador: lcieza997566
- Empresa: Laboratorios Pincen S.A.
- Email: info@laboratoriospincen.com.ar
- WhatsApp: +54 9 11 7110-2222