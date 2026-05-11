from typing import Any, Dict, Optional

from fastapi import HTTPException as BaseHTTPException
from starlette import status


class HTTPException(BaseHTTPException):
    def __init__(
        self,
        status_code: int = 400,
        detail: Any = None,
        headers: Optional[Dict[str, Any]] = None,
    ) -> None:
        status_code = status_code or getattr(self, "status_code", 400)
        detail = detail or getattr(self, "detail", "")
        headers = headers or getattr(self, "headers", None)
        super().__init__(status_code, detail, headers)


class DuplicatedError(HTTPException):
    def __init__(
        self, detail: Any = None, headers: Optional[Dict[str, Any]] = None
    ) -> None:
        super().__init__(status.HTTP_400_BAD_REQUEST, detail, headers)

    def __str__(self):
        return self.__repr__()


class NotAuthorizedError(HTTPException):
    status_code = status.HTTP_401_UNAUTHORIZED
    detail = "Authentication credentials were not provided"


class NotFoundError(HTTPException):
    status_code = status.HTTP_404_NOT_FOUND
    detail = "Not found."


class OrganizationNotFoundError(NotFoundError):
    detail = "Organization not found."


class ValidationError(HTTPException):
    def __init__(
        self, detail: Any = None, headers: Optional[Dict[str, Any]] = None
    ) -> None:
        # if isinstance(detail, dict):
        #     detail = json.dumps(detail)
        super().__init__(status.HTTP_400_BAD_REQUEST, detail, headers)


class PermissionDenied(HTTPException):
    status_code = status.HTTP_403_FORBIDDEN
    detail = "You do not have permission to perform this action."
