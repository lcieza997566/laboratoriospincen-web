"""
Aplicación FastAPI principal para despliegue en Railway/Render.
Compatible con uvicorn y variables de entorno estándar.
"""
from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, PlainTextResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker

from db import get_connection
from models import Base, Order, OrderItem, Event, ORDER_STATUSES
from settings import Settings
from catalog import load_catalog, QuoteError, quote
from orders import create_order as create_order_func, hash_token, generate_code, generate_token, anonymize, whatsapp_url
from mercadopago import MercadoPagoClient, MercadoPagoError
from notify import configured as email_configured, send_order_email
from validation import PROVINCES


# --- Configuración ---
settings = Settings()

# --- Motor de base de datos ---
engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Crear tablas si no existen
    Base.metadata.create_all(engine)
    yield


app = FastAPI(
    title="DiptoKill API",
    version="0.1.0",
    lifespan=lifespan,
)

# --- CORS para permitir peticiones desde el frontend de Vercel ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://laboratoriospincen.vercel.app",
        "https://institucional.laboratoriospincen.com.ar",
        "https://www.laboratoriospincen.com.ar",
        "https://diptokill-bt.com.ar",
        "http://localhost:4321",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Dependencias ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def require_app_key(x_api_key: str = Header(default="")):
    if not settings.app_api_key:
        raise HTTPException(503, "La API no está configurada (falta APP_API_KEY).")
    import secrets
    if not secrets.compare_digest(x_api_key, settings.app_api_key):
        raise HTTPException(401, "No autorizado.")


def require_admin(x_admin_key: str = Header(default="")):
    if not settings.admin_api_key:
        raise HTTPException(503, "El panel de administración no está configurado (falta ADMIN_API_KEY).")
    import secrets
    if not secrets.compare_digest(x_admin_key, settings.admin_api_key):
        raise HTTPException(401, "No autorizado.")


# --- Modelos de request ---
class Item(BaseModel):
    product_id: str
    quantity: int = Field(ge=1, le=50)


class QuoteIn(BaseModel):
    items: list[Item]
    shipping_method: str = "caba_gba"
    payment_method: str = "transferencia"


class CustomerIn(BaseModel):
    first_names: str
    last_names: str
    age: int
    email: str
    phone: str


class AddressIn(BaseModel):
    street: str = ""
    city: str = ""
    province: str = ""
    postal_code: str = ""


class OrderIn(BaseModel):
    customer: CustomerIn
    address: AddressIn
    items: list[Item]
    shipping_method: str
    payment_method: str
    notes: str = ""
    privacy_accepted: bool = False
    reminders_opt_in: bool = False


class StatusIn(BaseModel):
    status: str
    tracking_code: str | None = None


# --- Endpoints ---

@app.get("/health")
def health():
    return {
        "status": "ok",
        "database_url_set": bool(settings.database_url),
        "app_api_key_set": bool(settings.app_api_key),
        "admin_api_key_set": bool(settings.admin_api_key),
        "mercadopago_token_set": bool(settings.mp_access_token),
        "public_base_url": settings.public_base_url,
    }


@app.get("/api/health")
def health_api():
    return health()


@app.get("/v1/catalog")
def get_catalog(_: None = __import__('fastapi').Depends(require_app_key)):
    cat = load_catalog()
    return {
        "show_list_price": cat["show_list_price"],
        "free_shipping_over": cat["free_shipping_over"],
        "shipping": cat["shipping"],
        "transfer_discount_pct": cat["transfer_discount_pct"],
        "products": cat["products"],
        "provinces": PROVINCES,
    }


@app.get("/api/v1/catalog")
def get_catalog_api(_: None = __import__('fastapi').Depends(require_app_key)):
    return get_catalog(_)


@app.post("/v1/quote")
def post_quote(body: QuoteIn, _: None = __import__('fastapi').Depends(require_app_key)):
    try:
        q = quote([i.model_dump() for i in body.items], body.shipping_method, body.payment_method)
    except QuoteError as exc:
        raise HTTPException(422, str(exc)) from exc
    return {
        "lines": [{"product_id": l.product_id, "name": l.name, "unit_price": l.unit_price, "quantity": l.quantity, "total": l.total} for l in q.lines],
        "subtotal": q.subtotal,
        "shipping": q.shipping,
        "transfer_discount": q.transfer_discount,
        "total": q.total,
        "free_shipping": q.free_shipping,
        "bottles": q.bottles,
        "free_shipping_over": load_catalog()["free_shipping_over"],
    }


@app.post("/api/v1/quote")
def post_quote_api(body: QuoteIn, _: None = __import__('fastapi').Depends(require_app_key)):
    return post_quote(body, _)


@app.post("/v1/orders", status_code=201)
def post_order(body: OrderIn, db: Session = __import__('fastapi').Depends(get_db), _: None = __import__('fastapi').Depends(require_app_key)):
    try:
        order, token = create_order_func(db, settings, body.model_dump())
    except Exception as exc:
        raise HTTPException(422, {"message": "Revisá los datos del pedido.", "errors": str(exc)}) from exc

    return {
        "code": order.code,
        "status": order.status,
        "total": order.total,
        "subtotal": order.subtotal,
        "shipping": order.shipping,
        "transfer_discount": order.transfer_discount,
        "payment_method": order.payment_method,
        "items": [{"name": i.name, "quantity": i.quantity, "unit_price": i.unit_price} for i in order.items],
        "tracking_code": order.tracking_code,
        "created_at": order.created_at.isoformat(),
        "payment": {
            "method": order.payment_method,
            "amount": order.total,
        },
        "whatsapp_url": whatsapp_url(order, settings),
        "access_token": token,
    }


@app.post("/api/v1/orders")
def post_order_api(body: OrderIn, db: Session = __import__('fastapi').Depends(get_db), _: None = __import__('fastapi').Depends(require_app_key)):
    return post_order(body, db, _)


@app.get("/v1/orders/{code}")
def get_order(code: str, x_order_token: str = Header(default=""), db: Session = __import__('fastapi').Depends(get_db), _: None = __import__('fastapi').Depends(require_app_key)):
    order = db.scalar(select(Order).where(Order.code == code.upper()))
    if order is None or not __import__('secrets').compare_digest(hash_token(x_order_token), order.access_token_hash):
        raise HTTPException(404, "Pedido no encontrado.")
    return {
        "code": order.code,
        "status": order.status,
        "total": order.total,
        "items": [{"name": i.name, "quantity": i.quantity, "unit_price": i.unit_price} for i in order.items],
        "payment": {"method": order.payment_method, "amount": order.total},
    }


@app.get("/api/v1/orders/{code}")
def get_order_api(code: str, x_order_token: str = Header(default=""), db: Session = __import__('fastapi').Depends(get_db), _: None = __import__('fastapi').Depends(require_app_key)):
    return get_order(code, x_order_token, db, _)


@app.get("/v1/privacy")
def privacy():
    return {
        "version": settings.privacy_version,
        "text": "Los datos que ingresás serán tratados por " + settings.company_name + " (CUIT " + settings.company_cuit + ").",
        "controller": {"name": settings.company_name, "cuit": settings.company_cuit},
    }


@app.get("/api/v1/privacy")
def privacy_api():
    return privacy()


@app.get("/admin/orders")
def admin_orders(status: str | None = None, limit: int = Query(100, le=500), db: Session = __import__('fastapi').Depends(get_db), _: None = __import__('fastapi').Depends(require_admin)):
    stmt = select(Order).order_by(Order.created_at.desc()).limit(limit)
    if status:
        stmt = stmt.where(Order.status == status)
    orders = db.scalars(stmt).all()
    return [
        {
            "code": o.code,
            "status": o.status,
            "total": o.total,
            "customer": f"{o.first_names} {o.last_names}",
            "email": o.email,
            "phone": o.phone,
            "created_at": o.created_at.isoformat(),
        }
        for o in orders
    ]


@app.get("/api/admin/orders")
def admin_orders_api(status: str | None = None, limit: int = Query(100, le=500), db: Session = __import__('fastapi').Depends(get_db), _: None = __import__('fastapi').Depends(require_admin)):
    return admin_orders(status, limit, db, _)


# --- Páginas legales (HTML) ---
@app.get("/privacidad", response_class=HTMLResponse)
def privacidad_html():
    return """
    <!doctype html>
    <html lang="es-AR">
    <head><meta charset="utf-8"><title>Política de Privacidad - DiptoKill-Bt</title></head>
    <body>
        <h1>Política de Privacidad</h1>
        <p>Responsable: Laboratorios Pincen S.A. — CUIT 30-70923985-2</p>
        <p>Email: info@laboratoriospincen.com.ar</p>
        <p>WhatsApp: +54 9 11 7110-2222</p>
    </body>
    </html>
    """


@app.get("/eliminar-datos", response_class=HTMLResponse)
def eliminar_datos_html():
    return """
    <!doctype html>
    <html lang="es-AR">
    <head><meta charset="utf-8"><title>Eliminación de datos - DiptoKill-Bt</title></head>
    <body>
        <h1>Eliminación de datos</h1>
        <p>Escribí a info@laboratoriospincen.com.ar para solicitar la supresión de tus datos.</p>
    </body>
    </html>
    """