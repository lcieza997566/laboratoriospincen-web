FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copiar e instalar dependencias Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código de la aplicación
COPY app/ ./app/
COPY alembic.ini ./alembic.ini
COPY alembic/ ./alembic/

# Copiar variables de entorno (se montarán como secret en producción)
COPY .env.example .env

# Puerto de la aplicación
EXPOSE 8000

# Comando por defecto (se sobrescribe en producción con systemd o supervisord)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]