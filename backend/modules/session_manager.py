# backend/modules/session_manager.py
import uuid
from typing import Dict, Any

# Simple in-memory sessions (replace with Redis for production)
SESSIONS: Dict[str, Dict[str, Any]] = {}

def new_session():
    sid = str(uuid.uuid4())
    SESSIONS[sid] = {"id": sid}
    return sid

def get_session(sid: str):
    return SESSIONS.get(sid)

def set_session_data(sid: str, key: str, value):
    if sid not in SESSIONS:
        SESSIONS[sid] = {"id": sid}
    SESSIONS[sid][key] = value

def clear_session(sid: str):
    SESSIONS.pop(sid, None)
