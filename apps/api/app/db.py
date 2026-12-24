from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from .settings import settings


def make_engine(database_url: str | None = None):
    url = database_url or settings.database_url
    connect_args = {}
    if url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    return create_engine(url, connect_args=connect_args, poolclass=StaticPool if url.startswith("sqlite") else None)


def make_session_factory(engine=None):
    if engine is None:
        engine = make_engine()
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, class_=Session)