import logging
from contextvars import ContextVar
from pathlib import Path
from typing import ClassVar, List, Optional, Union

from pydantic import AnyHttpUrl, BaseSettings, HttpUrl, PostgresDsn, validator

BASE_DIR = Path(__name__).parent

env_path = BASE_DIR / ".env"

current_tenant_schema: ContextVar[str] = ContextVar(
    "current_tenant_schema", default="public"
)


def configure_logger() -> logging.Logger:
    logger = logging.getLogger("sqs_listener")
    logger.setLevel(logging.INFO)
    formatstr = "[%(asctime)s - %(name)s - %(levelname)s]  %(message)s"
    formatter = logging.Formatter(formatstr)

    sh = logging.StreamHandler()
    sh.setFormatter(formatter)
    logger.addHandler(sh)

    fh = logging.FileHandler("logger.log")
    fh.setFormatter(formatter)
    logger.addHandler(fh)

    return logger


class Settings(BaseSettings):
    DOMAIN: str = ""
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = ""
    # 60 minutes * 12 hours = 12 hours
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 12
    # 60 minutes * 24 hours * 3 days = 3 days
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 3
    SERVER_NAME: str = ""
    SERVER_HOST: Optional[AnyHttpUrl] = None
    # BACKEND_CORS_ORIGINS is a JSON-formatted list of origins
    # e.g: '["http://localhost", "http://localhost:4200", "http://localhost:3000", \
    # "http://localhost:8080", "http://local.dockertoolbox.tiangolo.com"]'
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []
    TIMEZONE: Optional[str] = "UTC"

    # data migration
    ADMIN_USER_ID: Optional[int] = None

    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    PROJECT_NAME: str = "Dashboards"
    SENTRY_ENV: Optional[str] = ""
    SENTRY_DSN: Optional[HttpUrl] = None
    SENTRY_TRACE_SAMPLE_RATE: float = 0.0

    DATABASE_URL: Optional[PostgresDsn] = None
    PUBLIC_SCHEMA_NAME: str = "public"

    ALGORITHM = "HS256"

    # find query
    PAGE = 1
    PER_PAGE = 25
    ORDERING = "-id"
    REDIS_URL: Optional[str] = None

    HR_HUB_API_BASE_URL: Optional[str] = None
    WEAVES_API_BASE_URL: Optional[str] = None
    WEAVES_TOKEN: Optional[str] = None
    ORCHESTRATION_API_BASE_URL: Optional[str] = None
    ORCHESTRATION_TOKEN: Optional[str] = None
    DATA_FORMULATION_API_BASE_URL: Optional[str] = None
    DATA_FORMULATION_TOKEN: Optional[str] = None

    ADMIN_USERNAME: Optional[str] = None
    ADMIN_PASSWORD: Optional[str] = None

    # AWS
    AWS_ORCHESTRATION_URL: Optional[str] = None
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: Optional[str] = None
    AWS_DASHBOARD_SQS_QUEUE_URL: Optional[str] = None
    DELETE_SQS_MESSAGES: Optional[bool] = True
    IS_SNS_MESSAGING_ENABLED: Optional[bool] = True
    SNS_TOPIC_ARN: Optional[str] = None

    # SALESFORCE
    SALESFORCE_CONSUMER_KEY: Optional[str] = None
    SALESFORCE_CONSUMER_SECRET: Optional[str] = None

    LOGGER: ClassVar[logging.Logger] = configure_logger()

    # CELERY
    CELERY_BROKER_URL: Optional[str] = "redis://"

    @property
    def CELERY_RESULT_BACKEND(self):
        return self.CELERY_BROKER_URL

    class Config:
        env_file = env_path
        case_sensitive = True


settings = Settings()
