"""Retrieval over the SQLite-vec knowledge base."""
from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from functools import lru_cache

import sqlite_vec
from sentence_transformers import SentenceTransformer

from src.config import VECTOR_DB
from src.rag.index import EMBED_MODEL


@dataclass
class Hit:
    source: str
    module: str | None
    lesson: str | None
    kind: str           # 'transcript' | 'doc'
    text: str
    score: float        # cosine distance; lower = closer


@lru_cache(maxsize=1)
def _model() -> SentenceTransformer:
    return SentenceTransformer(EMBED_MODEL, device="cpu")


@lru_cache(maxsize=1)
def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(VECTOR_DB)
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)
    return conn


def search(
    query: str,
    k: int = 6,
    *,
    kind: str | None = None,        # 'transcript' | 'doc'
    module_contains: str | None = None,
) -> list[Hit]:
    vec = _model().encode(query, normalize_embeddings=True).tolist()
    sql = (
        "SELECT c.source, c.module, c.lesson, c.kind, c.text, v.distance "
        "FROM vec_chunks v JOIN chunks c ON c.id = v.rowid "
        "WHERE v.embedding MATCH ? AND k = ? "
    )
    params: list[object] = [json.dumps(vec), k * 4]   # over-fetch then filter
    rows = _conn().execute(sql, params).fetchall()
    hits: list[Hit] = []
    for src, mod, les, knd, text, dist in rows:
        if kind and knd != kind:
            continue
        if module_contains and (not mod or module_contains.lower() not in mod.lower()):
            continue
        hits.append(Hit(src, mod, les, knd, text, float(dist)))
        if len(hits) >= k:
            break
    return hits


def format_hits(hits: list[Hit], max_chars: int = 4000) -> str:
    out: list[str] = []
    used = 0
    for h in hits:
        loc = f"{h.module or '?'} / {h.lesson or '?'}" if h.module else h.source
        block = f"### [{h.kind}] {loc}  (score={h.score:.3f})\n{h.text}\n"
        if used + len(block) > max_chars:
            break
        out.append(block)
        used += len(block)
    return "\n".join(out) or "(no relevant passages found)"
