from pydantic import BaseModel

from app.utils.hashing import report_input_hash


class Snapshot(BaseModel):
    home_xg: float
    away_xg: float
    note: str


def test_hash_is_stable_and_lowercase_hex() -> None:
    snap = Snapshot(home_xg=1.234567, away_xg=0.5, note="Lagos é")
    first = report_input_hash(snap, "v1", "model-a")
    assert first == report_input_hash(
        Snapshot(note="Lagos é", away_xg=0.5, home_xg=1.234567), "v1", "model-a"
    )
    assert len(first) == 64
    assert first == first.lower()


def test_hash_changes_with_any_input() -> None:
    snap = Snapshot(home_xg=1.0, away_xg=0.5, note="x")
    base = report_input_hash(snap, "v1", "model-a")
    assert report_input_hash(snap, "v2", "model-a") != base
    assert report_input_hash(snap, "v1", "model-b") != base
    assert report_input_hash(snap.model_copy(update={"home_xg": 1.000001}), "v1", "model-a") != base
