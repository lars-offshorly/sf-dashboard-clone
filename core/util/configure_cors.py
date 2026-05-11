from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from core.conf import settings


def apply_cors(app: FastAPI):
    if settings.BACKEND_CORS_ORIGINS:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
