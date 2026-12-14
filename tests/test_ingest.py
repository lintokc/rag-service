import json
from pathlib import Path

import pytest

from app.ingest.__main__ import load_kb

KB = Path(__file__).resolve().parent.parent / "data" / "wixqa" / "kb_corpus.jsonl"


def write(tmp_path, records):
    p = tmp_path / "kb.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
    return p


def rec(i="a", **kw):
    return {"id": i, "url": "u", "contents": "c", "article_type": "article"} | kw


def test_committed_kb_is_valid():
    articles = load_kb(KB)
    assert len(articles) == 6221


def test_rejects_missing_field(tmp_path):
    with pytest.raises(ValueError, match="missing"):
        load_kb(write(tmp_path, [rec(contents="")]))


def test_rejects_duplicate_id(tmp_path):
    with pytest.raises(ValueError, match="duplicate"):
        load_kb(write(tmp_path, [rec("a"), rec("a")]))
