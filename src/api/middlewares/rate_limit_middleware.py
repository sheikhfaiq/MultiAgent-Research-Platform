from starlette.requests import Request
from starlette.types import ASGIApp, Receive, Scope, Send

class RateLimitMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        await self.app(scope, receive, send)
