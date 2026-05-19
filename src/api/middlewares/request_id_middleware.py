from starlette.requests import Request
from starlette.types import ASGIApp, Receive, Scope, Send
import uuid

class RequestIdMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] == "http":
            request_id = str(uuid.uuid4())
            scope["headers"].append((b"x-request-id", request_id.encode()))
        await self.app(scope, receive, send)
