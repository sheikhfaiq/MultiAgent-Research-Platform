from starlette.requests import Request
from starlette.types import ASGIApp, Receive, Scope, Send
import logging

logger = logging.getLogger("autonomous_platform.middleware")

class LoggingMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] == "http":
            logger.info(f"Incoming request: {scope.get('path')}")
        await self.app(scope, receive, send)
