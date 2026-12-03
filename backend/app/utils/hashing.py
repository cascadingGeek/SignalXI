import hashlib
import json

from pydantic import BaseModel


def report_input_hash(engine_snapshot: BaseModel, prompt_version: str, llm_model: str) -> str:
    """SHA-256 hex of the canonical JSON of a report's inputs (spec _root 0005, value sourcing)."""
    payload = {
        "engine_snapshot": engine_snapshot.model_dump(mode="json"),
        "prompt_version": prompt_version,
        "llm_model": llm_model,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
