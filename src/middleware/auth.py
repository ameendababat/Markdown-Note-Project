from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from src.utils.security import decode_token


class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, exclude_paths=None):
        super().__init__(app)
        self.exclude_paths = exclude_paths or ["/docs", "/openapi.json", "/redoc"]

    async def dispatch(self, request: Request, call_next):
        if any(request.url.path.startswith(path) for path in self.exclude_paths):
            return await call_next(request)

        auth_header = request.headers.get("Authorization")
        user_email = None

        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            try:
                payload = decode_token(token)
                user_email = payload.get("sub")
            except Exception:
                user_email = None

        # request.state.user_email = user_email
        setattr(request.state, "user_email", user_email)

        response = await call_next(request)
        return response
