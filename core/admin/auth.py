from datetime import datetime, timedelta
from typing import Optional

from jose import ExpiredSignatureError, JWTError, jwt
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from starlette.responses import RedirectResponse

from core.conf import settings


def create_jwt_token(data: dict):
    if not data.get("sub"):
        data["sub"] = settings.PROJECT_NAME
    data["exp"] = datetime.utcnow() + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    return jwt.encode(data, settings.SECRET_KEY, settings.ALGORITHM)


def decode_jwt_token(token: str):
    try:
        # Verify and decode the JWT token
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        username, password = form["username"], form["password"]
        if username != settings.ADMIN_USERNAME or password != settings.ADMIN_PASSWORD:
            return False
        request.session.update({"token": create_jwt_token({"username": username})})
        return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> Optional[RedirectResponse]:
        token = request.session.get("token")
        decoded_token = decode_jwt_token(token) if token else {}
        if (
            not token
            or not decoded_token
            or settings.ADMIN_USERNAME != decoded_token.get("username")
        ):
            return RedirectResponse(request.url_for("admin:login"), status_code=302)
        return None
