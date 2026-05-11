import uvicorn
from fastapi import FastAPI

from core.conf import settings
from core.container import Container
from core.admin.config import init_admin
from core.util.configure_cors import apply_cors
from core.util.error_handler import change_errors
from core.util.schema import apply_schema
from utils import traces_sampler
from v1.routes import routers as v1_routers
from core.util.class_object import singleton
import sentry_sdk


@singleton
class AppCreator:
    def __init__(self):
        # set sentry error handler
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            environment=settings.SENTRY_ENV,
            traces_sample_rate=settings.SENTRY_TRACE_SAMPLE_RATE,
            traces_sampler=traces_sampler,
        )
        # set app default
        self.app = FastAPI(
            title=settings.PROJECT_NAME,
            openapi_url=f"{settings.API_V1_STR}/openapi.json",
            docs_url="/api-docs/swagger/",
            redoc_url="/api-docs/redoc/",
            version="0.0.1",
        )

        # set db and container
        self.container = Container()
        self.db = self.container.db()

        # set cors
        apply_schema(self.app)
        apply_cors(self.app)
        change_errors(self.app)
        init_admin(self.app)

        self.app.include_router(v1_routers, prefix=settings.API_V1_STR)


app_creator = AppCreator()
app = app_creator.app
db = app_creator.db
container = app_creator.container

if __name__ == "__main__":
    # Local run

    uvicorn.run("main:app", port=8001, reload=True)
