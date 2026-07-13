from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SessionState:
    session_id: str
    user_id: str | None = None
    last_order_id: str | None = None
    last_intent: str | None = None
    recent_messages: list[str] = field(default_factory=list)


SESSION_STORE: dict[str, SessionState] = {}


def get_session_state(session_id: str | None, user_id: str | None = None) -> SessionState:
    resolved_session_id = session_id or "default-session"
    if resolved_session_id not in SESSION_STORE:
        SESSION_STORE[resolved_session_id] = SessionState(session_id=resolved_session_id, user_id=user_id)
    state = SESSION_STORE[resolved_session_id]
    if user_id and not state.user_id:
        state.user_id = user_id
    return state


def update_session_context(session_id: str | None, session_state: SessionState) -> None:
    resolved_session_id = session_id or session_state.session_id
    SESSION_STORE[resolved_session_id] = session_state


def build_context_snapshot(session_state: SessionState) -> str:
    parts = ["[Context]"]
    if session_state.user_id:
        parts.append(f"用户ID：{session_state.user_id}")
    if session_state.last_order_id:
        parts.append(f"最近订单号：{session_state.last_order_id}")
    if session_state.last_intent:
        parts.append(f"最近意图：{session_state.last_intent}")
    return " | ".join(parts)
