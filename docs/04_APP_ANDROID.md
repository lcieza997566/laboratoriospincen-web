# App Android — DiptoKill-Cuidémonos del Dengue

El código de la app está en el repositorio separado:
`https://github.com/lcieza997566/DiptoKill-Cuidemonos`

## Estructura del repositorio de la app

```
DiptoKill-Cuidemonos/
├── android/           # Proyecto Android (Kotlin, Multi-module)
│   ├── app/           # Pantallas y red
│   ├── core/          # Lógica de dominio (Kotlin puro + tests)
│   ├── build.gradle.kts
│   ├── settings.gradle.kts
│   └── gradle.properties
├── backend/           # Código compartido con la API FastAPI
├── site/              # Páginas legales HTML (privacidad, eliminar-datos)
├── store/             # Assets para Play Store (icon, screenshots, feature graphic)
└── docs/              # Documentación (07_GENERAR_EL_APK.md, etc.)
```

## Requisitos para Play Store

| Requisito | Estado | Acción |
|-----------|--------|--------|
| Target SDK 34 | ⏳ Pendiente | Actualizar `android/app/build.gradle.kts` |
| 64-bit only (arm64-v8a) | ⏳ Pendiente | Configurar `ndk { abiFilters }` |
| App Bundle firmado (.aab) | ⏳ Pendiente | Crear `android/keystore.properties` y `release.properties` |
| Data Safety Form | ⏳ Pendiente | Mapear a `privacidad.html` |
| Privacy Policy URL | ✅ Listo | `https://www.laboratoriospincen.com.ar/api/privacidad` |
| Crash reporting | ⏳ Pendiente | Integrar Firebase Crashlytics |

## Generar APK/AAB firmado

Ver `docs/07_GENERAR_EL_APK.md` en el repositorio de la app.

Resumen:
1. Crear `android/keystore.properties` (gitignored) con ruta al keystore, alias y passwords
2. Crear `android/release.properties` (gitignored) con `APP_API_KEY`, `MP_ACCESS_TOKEN`, URL del backend
3. Ejecutar `./gradlew :app:bundleRelease` para generar el AAB
4. Subir el AAB a Play Console → Internal Testing → Closed → Open

## Conexión app ↔ backend

La app se conecta al backend FastAPI mediante:
- URL pública del backend (configurable en la app o embebida en release)
- `APP_API_KEY` para autenticar requests
- Endpoints: `/v1/catalog`, `/v1/quote`, `/v1/orders`, `/v1/arbovirus`

## Play Console Track recomendada

1. **Internal Testing**: 10-20 testers internos
2. **Closed Testing**: Grupo más amplio
3. **Open Testing**: Abierto a cualquiera
4. **Production**: Lanzamiento público

Cada track requiere revisión de la política de privacidad y Data Safety Form.