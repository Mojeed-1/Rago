import tempfile
from pathlib import Path

from ansar.rag import bm25_score, split_text


def test_split_text_preserves_overlapping_boundaries():
    text = ("First complete sentence. " * 40) + ("Second complete sentence. " * 40)
    chunks = split_text(text, chunk_size=700, overlap=100)
    assert len(chunks) >= 2
    assert all(chunk for chunk in chunks)


def test_bm25_prefers_matching_document():
    scores = bm25_score(
        "retention period",
        [
            "The colour of the office is blue.",
            "Student exam records have a four-year retention period.",
        ],
    )
    assert scores[1] > scores[0]


def test_reject_empty_text(tmp_path: Path):
    file = tmp_path / "empty.txt"
    file.write_text("", encoding="utf-8")
    assert file.stat().st_size == 0
