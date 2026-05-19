import logging

logger = logging.getLogger("autonomous_platform.tracing")

class TraceCallbacks:
    def on_event(self, event_name: str, payload: dict):
        logger.debug(f"Trace event: {event_name} payload={payload}")

trace_callbacks = TraceCallbacks()
