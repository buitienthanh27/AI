import contextvars
from typing import Optional

# Context variable to hold the current Trace ID
current_trace_id: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "current_trace_id", default=None
)

def get_trace_id() -> Optional[str]:
    return current_trace_id.get()

def set_trace_id(trace_id: str) -> contextvars.Token:
    return current_trace_id.set(trace_id)

def reset_trace_id(token: contextvars.Token):
    current_trace_id.reset(token)
