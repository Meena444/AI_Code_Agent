# ai_coding_agent/memory.py
import json
import os
from datetime import datetime

MEMORY_FILE = "memory.json"


def _load_memory():
    """Load memory from JSON file (if exists)."""
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"history": []}


def _save_memory(memory):
    """Save memory back to JSON file."""
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2)


def add_event(event_type: str, content: str):
    """Add an event to memory (like a task, explanation, or modification)."""
    memory = _load_memory()
    memory["history"].append({
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "type": event_type,
        "content": content
    })
    # keep only last 50 entries for short-term memory
    memory["history"] = memory["history"][-50:]
    _save_memory(memory)


def get_recent(n: int = 5):
    """Get the last n memory entries."""
    memory = _load_memory()
    return memory["history"][-n:]


