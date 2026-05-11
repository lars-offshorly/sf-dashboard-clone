from fastapi import FastAPI
from sqladmin import Admin

from core.admin.auth import AdminAuth
from core.admin.views import add_views
from core.conf import settings
from core.models.commons.database import engine


def init_admin(app: FastAPI):
    admin = Admin(
        app=app,
        engine=engine,
        title="Dashboard Admin Panel",
        debug=True,
        authentication_backend=AdminAuth(secret_key=settings.SECRET_KEY),
    )
    add_views(admin)
