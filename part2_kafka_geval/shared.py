import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict

BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
JUDGE_MODEL = os.getenv("JUDGE_MODEL", OLLAMA_MODEL)

TOPIC_INBOX = "inbox"
TOPIC_TASKS = "tasks"
TOPIC_DRAFTS = "drafts"
TOPIC_FINAL = "final"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_correlation_id() -> str:
    return str(uuid.uuid4())


def make_payload(role: str, correlation_id: str, content: str, question: str = "", **extras: Any) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "role": role,
        "correlation_id": correlation_id,
        "question": question,
        "content": content,
        "timestamp": now_iso(),
    }
    payload.update(extras)
    return payload


def dumps(payload: Dict[str, Any]) -> bytes:
    return json.dumps(payload).encode("utf-8")


def loads(raw: bytes) -> Dict[str, Any]:
    return json.loads(raw.decode("utf-8"))
