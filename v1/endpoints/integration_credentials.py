from typing import Dict

from core.dto.common.user import User
from core.security.permissions import is_integration_credentials_owner
from core.dto.request.integration_credentials import (
    FilterIntegrationCredentialsDto,
)

from fastapi import APIRouter, Depends

from core.security.auth import is_authenticated
from core.services.integration_credentials import (
    IntegrationCredentialsService,
    get_integration_credentials_service,
)

router = APIRouter(tags=["integration credentials"])


@router.get("/integration-credentials/")
def get_integration_credentials(
    user: User = Depends(is_authenticated),
    schema: FilterIntegrationCredentialsDto = Depends(),
    service: IntegrationCredentialsService = Depends(
        get_integration_credentials_service
    ),
):
    schema.created_by = user.id
    return service.get_list(schema)


@router.delete("/integration-credentials/{pk}/")
def delete_integration_credentials(
    pk: int,
    is_integration_credentials_owner: bool = Depends(is_integration_credentials_owner),
    service: IntegrationCredentialsService = Depends(
        get_integration_credentials_service
    ),
) -> Dict[str, str]:
    service.remove_by_id(pk)
    return {"message": "Successfully deleted!"}
