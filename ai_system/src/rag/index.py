"""Build / refresh the SQLite-vec knowledge base over the course corpus."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
from pathlib import Path
from typing import Iterable

import sqlite_vec
from sentence_transformers import SentenceTransformer

from src.config import EXTRACTED_DIR, TRANSCRIPTS_DIR, VECTOR_DB

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBED_DIM = 384
CHUNK_TOKENS = 512
CHUNK_OVERLAP = 64


def _open_db() -> sqlite3.Connection:
    conn = sqlite3.connect(VECTOR_DB)
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)
    conn.executescript(
        f"""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY,
            source TEXT NOT NULL,
            module TEXT,
            lesson TEXT,
            kind TEXT,             -- 'transcript' | 'doc'
            chunk_index INTEGER,
            text TEXT NOT NULL,
            sha TEXT UNIQUE
        );
        CREATE VIRTUAL TABLE IF NOT EXISTS vec_chunks USING vec0(
            embedding float[{EMBED_DIM}]
        );
        CREATE INDEX IF NOT EXISTS idx_chunks_source ON chunks(source);
        CREATE INDEX IF NOT EXISTS idx_chunks_module ON chunks(module);
        """
    )
    return conn


def _split_chunks(text: str) -> Iterable[str]:
    # naive token-ish splitter: ~4 chars/token; produces overlapping windows
    words = text.split()
    win = CHUNK_TOKENS
    step = win - CHUNK_OVERLAP
    for i in range(0, max(1, len(words)), step):
        yield " ".join(words[i : i + win])
        if i + win >= len(words):
            break


_MODULE_RE = re.compile(r"^(\d+)\.\s*([^_/]+?)(?:__|$)")


def _parse_module_lesson(stem: str) -> tuple[str | None, str | None]:
    parts = stem.split("__")
    module = parts[1] if len(parts) > 1 else None
    lesson = parts[-1] if len(parts) > 2 else None
    return module, lesson


def _iter_corpus() -> Iterable[tuple[Path, str]]:
    for p in sorted(EXTRACTED_DIR.glob("*.md")):
        yield p, "doc"
    for p in sorted(TRANSCRIPTS_DIR.glob("*.txt")):
        yield p, "transcript"


def rebuild(force: bool = False) -> None:
    if force and VECTOR_DB.exists():
        VECTOR_DB.unlink()
    conn = _open_db()
    model = SentenceTransformer(EMBED_MODEL, device="cpu")
    inserted = 0
    skipped = 0
    for path, kind in _iter_corpus():
        text = path.read_text(encoding="utf-8")
        stem = path.stem
        module, lesson = _parse_module_lesson(stem)
        for idx, chunk in enumerate(_split_chunks(text)):
            sha = hashlib.sha256(f"{stem}::{idx}::{chunk}".encode()).hexdigest()
            cur = conn.execute("SELECT id FROM chunks WHERE sha = ?", (sha,))
            if cur.fetchone():
                skipped += 1
                continue
            vec = model.encode(chunk, normalize_embeddings=True).tolist()
            cur = conn.execute(
                "INSERT INTO chunks (source, module, lesson, kind, chunk_index, text, sha) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (str(path), module, lesson, kind, idx, chunk, sha),
            )
            chunk_id = cur.lastrowid
            conn.execute(
                "INSERT INTO vec_chunks (rowid, embedding) VALUES (?, ?)",
                (chunk_id, json.dumps(vec)),
            )
            inserted += 1
    conn.commit()
    conn.close()
    print(f"indexed: +{inserted} new chunks, {skipped} unchanged")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild", action="store_true", help="drop and rebuild from scratch")
    args = ap.parse_args()
    rebuild(force=args.rebuild)


if __name__ == "__main__":
    main()
