from typing import Any

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from pydantic import schema
from pydantic.fields import ModelField

from core.conf import settings


def apply_schema(app: FastAPI):
    def field_schema(field: ModelField, **kwargs: Any) -> Any:
        if field.field_info.extra.get("hidden_from_schema", False):
            raise schema.SkipField(f"{field.name} field is being hidden")
        else:
            return original_field_schema(field, **kwargs)

    original_field_schema = schema.field_schema
    schema.field_schema = field_schema

    def custom_openapi():
        if app.openapi_schema:
            return app.openapi_schema
        openapi_schema = get_openapi(
            title=settings.PROJECT_NAME,
            version="0.0.1",
            routes=app.routes,
        )

        for route in openapi_schema["paths"].values():
            for operation in route.values():
                responses = operation.get("responses", {})
                if "422" in responses:
                    response = responses["422"]

                    response["description"] = "Bad Request"
                    response["content"]["application/json"]["example"] = {
                        "field": ["field is required"]
                    }
                    response["content"]["application/json"]["schema"][
                        "title"
                    ] = "ErrorResponse"
                    responses[400] = responses.pop("422")

        app.openapi_schema = openapi_schema
        return app.openapi_schema

    app.openapi = custom_openapi  # type: ignore
