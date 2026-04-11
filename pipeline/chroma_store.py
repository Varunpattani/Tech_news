from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

import chromadb
from chromadb.api.shared_system_client import SharedSystemClient


DB_PATH = Path(__file__).resolve().parent.parent / "chroma_db"
COLLECTION_NAME = "ai_news"
FALLBACK_DB_PATH = Path(__file__).resolve().parent.parent / "chroma_db_fresh"


def _is_incompatible_schema_error(exc: Exception) -> bool:
    message = str(exc).lower()
    return (
        "collections.schema_str" in message
        or "could not fetch collections" in message
        or "no such column: collections." in message
        or "disk i/o error" in message
        or "error returned from database" in message
    )


def _backup_incompatible_store() -> Path | None:
    if not DB_PATH.exists():
        return None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = DB_PATH.with_name(f"{DB_PATH.name}_backup_{timestamp}")
    shutil.move(str(DB_PATH), str(backup_path))
    return backup_path


def _open_collection(path: Path):
    client = chromadb.PersistentClient(path=str(path))
    return client.get_or_create_collection(COLLECTION_NAME)


def _open_ephemeral_collection():
    client = chromadb.EphemeralClient()
    return client.get_or_create_collection(COLLECTION_NAME)


def get_collection():
    try:
        return _open_collection(DB_PATH)
    except Exception as exc:
        if not _is_incompatible_schema_error(exc):
            raise

        try:
            backup_path = _backup_incompatible_store()
        except Exception as backup_exc:
            backup_path = None
            print(
                "Detected an incompatible or corrupted ChromaDB store, "
                "but could not move it aside. "
                f"Original error: {exc}. Backup error: {backup_exc}"
            )
        else:
            if backup_path:
                print(
                    "Detected an incompatible ChromaDB schema. "
                    f"Backed up the old store to: {backup_path}"
                )

        SharedSystemClient.clear_system_cache()
        print(f"Using a fresh ChromaDB store at: {FALLBACK_DB_PATH}")
        try:
            return _open_collection(FALLBACK_DB_PATH)
        except Exception as fallback_exc:
            SharedSystemClient.clear_system_cache()
            print(
                "Persistent ChromaDB is unavailable in this environment. "
                f"Falling back to in-memory mode. Fallback error: {fallback_exc}"
            )
            return _open_ephemeral_collection()
