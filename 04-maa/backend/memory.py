import json
import os
import threading
from typing import Dict, List

_LOCK = threading.Lock()
MEMORY_FILE = os.path.join(os.path.dirname(__file__), 'memory_store.json')

# Ensure file exists
if not os.path.exists(MEMORY_FILE):
    with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
        json.dump({}, f)


def _read_all() -> Dict[str, List[Dict]]:
    with _LOCK:
        with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except Exception:
                return {}


def _write_all(data: Dict[str, List[Dict]]):
    with _LOCK:
        with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


def get_conversation(session_id: str):
    data = _read_all()
    return data.get(session_id, [])


def append_message(session_id: str, role: str, text: str):
    data = _read_all()
    conv = data.get(session_id, [])
    conv.append({'role': role, 'text': text})
    data[session_id] = conv
    _write_all(data)


def clear_session(session_id: str):
    data = _read_all()
    if session_id in data:
        del data[session_id]
        _write_all(data)
