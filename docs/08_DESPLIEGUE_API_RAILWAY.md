# Despliegue de la API en Railway

La API activa se encuentra en `apps/api/` y usa FastAPI. El directorio raíz `api/` es una implementación anterior y no debe seleccionarse para el servicio actual. Vercel sirve el frontend por separado.

1. En **Project → API Service → Settings**, confirma que el servicio despliega `apps/api/` y su `Dockerfile`.
2. En **Volumes**, abre el volumen persistente conectado a la API y copia el **Mount Path** exacto. Si no hay un volumen, agrégalo antes de continuar.
3. En **Variables**, configura `DATABASE_URL=sqlite:////<mount-path>/diptokill.db`, reemplazando `<mount-path>` por el valor exacto. No cambies la ruta existente hasta confirmar dónde está el archivo SQLite actual; de lo contrario la API podría iniciar una base vacía.
4. Configura las variables listadas en [apps/api/README.md](../apps/api/README.md), especialmente SMTP y las dos variables de acceso al tablero.
5. Mantén `STORE_SALES_ENABLED=false` hasta completar validaciones y recibir aprobación explícita.
6. Despliega y revisa `/health`. Debe informar `email_notifications: true` y `dashboard_auth_configured: true` antes de habilitar ventas.

### Cómo encontrar el Mount Path

En Railway: proyecto → servicio de la API → **Volumes** → selecciona el volumen conectado → copia **Mount Path**. No uses un valor supuesto como `/app/data`; confirma el que muestra Railway.

Con un Mount Path `/app/data`, el formato de SQLite sería `sqlite:////app/data/diptokill.db`. Si Railway muestra otra ruta, reemplaza `/app/data` por esa ruta.

El botón **Probar email** del tablero `/admin` valida el envío SMTP. La tienda permanecerá bloqueada hasta que se configure `STORE_SALES_ENABLED=true` durante el corte aprobado.

---

---

## Endpoints de la API (una vez desplegada)

| Método | Endpoint | Descripción | Auth |
|--------|----------|-------------|------|
| GET | `/health` | Estado de la API | No |
| GET | `/v1/catalog` | Catálogo de productos | X-API-Key |
| POST | `/v1/quote` | Cotizar carrito | X-API-Key |
| POST | `/v1/orders` | Crear pedido | X-API-Key |
| GET | `/v1/orders/{code}` | Ver pedido | X-API-Key + X-Order-Token |
| GET | `/v1/privacy` | Política de privacidad | No |
| GET | `/privacidad` | Página HTML privacidad | No |
| GET | `/eliminar-datos` | Página HTML eliminación datos | No |
| GET | `/admin/orders` | Listar pedidos | X-Admin-Key |

---

## Verificación

```bash
# Health check
curl https://tu-api.up.railway.app/health

# Catálogo
curl -H "X-API-Key: TU_API_KEY" \
  https://tu-api.up.railway.app/v1/catalog

# Webhook configurado en Mercado Pago:
# https://tu-api.up.railway.app/webhooks/mercadopago
```

---

## Solución de problemas

| Problema | Solución |
|----------|----------|
| 404 en `/health` | Verificá que el `Dockerfile` y `Procfile` estén en la carpeta `api/` |
| Error de base de datos | Verificá que `DATABASE_URL` esté configurado correctamente |
| CORS error | Revisá la allowlist de orígenes en `apps/api/app/main.py` |
| Webhook de MP no recibe | Configurá en Mercado Pago `https://tu-api.up.railway.app/webhooks/mercadopago` y verificá `MP_WEBHOOK_SECRET` |
