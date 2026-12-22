"""MongoDB connection management.

A single MongoClient is created per process (PyMongo pools connections
internally) and stored on `app.extensions`. Route handlers never touch the
client directly; service modules call `get_db()`.
"""
from __future__ import annotations

import logging

import certifi
from flask import Flask, current_app
from pymongo import MongoClient
from pymongo.database import Database

logger = logging.getLogger(__name__)


def _build_client(app: Flask) -> MongoClient:
    uri = app.config.get("MONGO_URI")
    if not uri:
        raise RuntimeError(
            "MONGO_URI is not set. Copy .env.example to .env and add your MongoDB Atlas connection string."
        )
    kwargs = dict(
        tz_aware=True,
        serverSelectionTimeoutMS=app.config["MONGO_SERVER_SELECTION_TIMEOUT_MS"],
        appname="athletiq",
    )
    # Atlas (mongodb+srv) always uses TLS. Point PyMongo at certifi's CA bundle so
    # python.org builds on macOS don't fail with CERTIFICATE_VERIFY_FAILED.
    if uri.startswith("mongodb+srv://") or "tls=true" in uri.lower() or "ssl=true" in uri.lower():
        kwargs["tlsCAFile"] = certifi.where()
    return MongoClient(uri, **kwargs)


def init_db(app: Flask, client=None) -> None:
    """Attach a MongoDB client and database handle to the app.

    `client` may be injected (tests pass a mongomock client).
    """
    if client is None:
        client = _build_client(app)
    app.extensions["mongo_client"] = client
    app.extensions["mongo_db"] = client[app.config["MONGO_DB_NAME"]]


def get_db() -> Database:
    return current_app.extensions["mongo_db"]


def ping(db: Database | None = None) -> bool:
    db = db if db is not None else get_db()
    db.command("ping")
    return True
