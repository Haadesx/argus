"""Canonical event model. Every ingested record becomes an Event with
explicit uncertainty flags; unknowns are never silently defaulted."""
import hashlib
from dataclasses import dataclass, field
from typing import Optional

SCHEMA_VERSION = 1


@dataclass
class Event:
    event_id: str
    source: str
    native_id: str
    session_id: Optional[str]
    kind: str                      # message | tool_call | session | delegation | verification | ...
    ts: Optional[float]            # epoch seconds; None = explicitly unknown
    ts_raw: Optional[str]
    role: Optional[str]
    model: Optional[str]
    provider: Optional[str]
    text: Optional[str]
    tool_name: Optional[str]
    token_in: Optional[int]
    token_out: Optional[int]
    finish_reason: Optional[str]
    parent_event_id: Optional[str]
    session_parent_id: Optional[str]
    quality: dict = field(default_factory=dict)
    payload: Optional[dict] = None
    schema_version: int = SCHEMA_VERSION

    @staticmethod
    def make_id(source: str, native_id: str) -> str:
        return hashlib.sha256(f"{source}:{native_id}".encode()).hexdigest()[:32]
