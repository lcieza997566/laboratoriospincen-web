from __future__ import annotations

from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ENV_PATH = Path(__file__).resolve().parent.parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(ENV_PATH), env_file_encoding="utf-8", extra="ignore")

    # --- Base de datos ---
    database_url: str = Field(default="sqlite:///./diptokill.db")

    # --- Seguridad API ---
    app_api_key: str = Field(default="")
    admin_api_key: str = Field(default="")

    # --- Mercado Pago ---
    mp_access_token: str = Field(default="")
    mp_webhook_secret: str = Field(default="")

    # --- WhatsApp / Contacto ---
    whatsapp_number: str = Field(default="5491171102222")

    # --- Empresa ---
    company_name: str = Field(default="Laboratorios Pincen S.A.")
    company_cuit: str = Field(default="30-70923985-2")
    payment_alias: str = Field(default="")

    # --- URLs ---
    public_base_url: str = Field(default="https://institucional.laboratoriospincen.com.ar")
    api_base_url: str = Field(default="https://diptokill-api-production.up.railway.app")

    # --- Privacidad ---
    privacy_version: str = Field(default="1.1")

    # --- Email (notificaciones) ---
    smtp_host: str = Field(default="")
    smtp_port: int = Field(default=587)
    smtp_user: str = Field(default="")
    smtp_password: str = Field(default="")
    smtp_from: str = Field(default="noreply@laboratoriospincen.com.ar")
    order_notification_email: str = Field(default="info@laboratoriospincen.com.ar")

    # --- Acceso al tablero interno ---
    dashboard_username: str = Field(default="lcieza@diptokill-bt.com.ar")
    dashboard_password: str = Field(default="")
    dashboard_session_secret: str = Field(default="")

    # --- Estado de lanzamiento ---
    store_sales_enabled: bool = Field(default=False)


settings = Settings()