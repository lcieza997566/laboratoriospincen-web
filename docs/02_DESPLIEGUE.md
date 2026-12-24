# Despliegue en Mesi (panel.com.ar)

## Requisitos previos

- Acceso SSH al servidor Mesi (panel.com.ar)
- Usuario con permisos para escribir en `/home/usuario/public_html/`
- Python 3.12+ instalado en el servidor (o usar Docker)
- Node.js 20+ para build local (o usar GitHub Actions)

## Opción A: Despliegue automático con GitHub Actions (recomendado)

### 1. Configurar secrets en GitHub

Ir a **Settings > Secrets and variables > Actions** del repositorio y agregar:

| Secret | Valor ejemplo | Descripción |
|--------|--------------|-------------|
| `MESI_HOST` | `tu-servidor.mesi.com.ar` | Host SSH del servidor Mesi |
| `MESI_USER` | `tuusuario` | Usuario SSH |
| `MESI_SSH_KEY` | `-----BEGIN OPENSSH PRIVATE KEY-----...` | Clave privada SSH (sin passphrase) |
| `MESI_REMOTE_PATH` | `/home/tuusuario/public_html/laboratoriospincen-site/` | Ruta remota del sitio web |
| `MESI_API_REMOTE_PATH` | `/home/tuusuario/api/` | Ruta remota de la API |
| `PUBLIC_API_URL` | `https://www.laboratoriospincen.com.ar/api` | URL base de la API |
| `PUBLIC_APP_API_KEY` | `abc123...` | Clave pública para el frontend |
| `PUBLIC_WHATSAPP_NUMBER` | `5491171102222` | Número de WhatsApp |
| `PUBLIC_COMPANY_NAME` | `Laboratorios Pincen S.A.` | Nombre de la empresa |
| `PUBLIC_COMPANY_CUIT` | `30-70923985-2` | CUIT de la empresa |

### 2. Hacer push a `main`

Cada push a la rama `main` dispara el workflow `.github/workflows/deploy.yml` que:
1. Construye el sitio Astro (`npm run build:web`)
2. Sincroniza `dist/` a Mesi vía rsync
3. (Opcional) Despliega la API si el commit contiene `[api]`

## Opción B: Despliegue manual

### 1. Build local

```bash
# Desde la raíz del repositorio
npm install
npm run build:web
# Genera apps/web/dist/
```

### 2. Subir archivos estáticos a Mesi

```bash
rsync -avzr --delete apps/web/dist/ tuusuario@tu-servidor.mesi.com.ar:/home/tuusuario/public_html/laboratoriospincen-site/
```

### 3. Desplegar API FastAPI

```bash
# En el servidor Mesi
ssh tuusuario@tu-servidor.mesi.com.ar

# Crear entorno virtual
cd ~/api
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configurar .env
cp .env.example .env
# Editar .env con valores reales (nano .env)

# Ejecutar migraciones
alembic upgrade head

# Iniciar servicio (systemd)
sudo nano /etc/systemd/system/diptokill-api.service
```

### 4. Servicio systemd para la API

```ini
[Unit]
Description=DiptoKill API
After=network.target

[Service]
User=tuusuario
WorkingDirectory=/home/tuusuario/api
EnvironmentFile=/home/tuusuario/api/.env
ExecStart=/home/tuusuario/api/.venv/bin/gunicorn -k uvicorn.workers.UvicornWorker -w 4 -b 127.0.0.1:8000 app.main:app
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable diptokill-api
sudo systemctl start diptokill-api
```

### 5. Nginx reverse proxy (configurar en Mesi)

```nginx
server {
    listen 443 ssl http2;
    server_name www.laboratoriospincen.com.ar;

    ssl_certificate /etc/letsencrypt/live/www.laboratoriospincen.com.ar/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/www.laboratoriospincen.com.ar/privkey.pem;

    # Sitio estático (Astro)
    location / {
        root /home/tuusuario/public_html/laboratoriospincen-site;
        try_files $uri $uri/ /index.html;
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }

    # API
    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # Webhooks Mercado Pago (sin cache)
    location /webhooks/mercadopago {
        proxy_pass http://127.0.0.1:8000/webhooks/mercadopago;
        proxy_cache off;
    }
}
```

```bash
sudo nginx -t
sudo systemctl reload nginx
```

## Verificación

```bash
# Health check de la API
curl https://www.laboratoriospincen.com.ar/api/health

# Ver que el sitio está online
curl -I https://www.laboratoriospincen.com.ar/

# Ver logs de la API
sudo journalctl -u diptokill-api -f
```

## Rollback

Como el sitio es estático, el rollback es trivial:

```bash
git revert <commit_problematico>
git push origin main
# GitHub Actions redploya automáticamente
```

Para la API, revertir el commit y volver a hacer push, o hacer `git checkout` de una versión anterior y redeployar.