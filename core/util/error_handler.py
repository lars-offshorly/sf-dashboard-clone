from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from core.exceptions import HTTPException


def change_errors(app: FastAPI):
    async def exception_handler(request: Request, exc: HTTPException, *_, **__):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": str(exc.detail)},
            headers=exc.headers,
        )

    async def validation_exception_handler(
        request: Request, exc: RequestValidationError, *_, **__
    ):
        """Pydantic ValidationError raise 400 instead of 422"""
        details = exc.errors()
        modified_details = {}
        for error in details:
            try:
                modified_details.update({error["loc"][1]: [error["msg"]]})
            except IndexError:
                modified_details.update({error["loc"][0]: [error["msg"]]})
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=modified_details,
        )

    app.add_exception_handler(HTTPException, exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
