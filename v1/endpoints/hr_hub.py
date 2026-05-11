from typing import Any, Dict, List

from dependency_injector.wiring import inject
from fastapi import APIRouter, Depends

from core.dto.common.user import User
from core.dto.request.hr_hub import HrHubDto
from core.security.auth import is_authenticated
from core.services.hr_hub import HrHubService

router = APIRouter(tags=["report"])


@router.get("/hr_hub/")
@inject
def get_hr_hub_info(
    filter_query: HrHubDto = Depends(),
    service: HrHubService = Depends(HrHubService),
    user: User = Depends(is_authenticated),
) -> Any:
    return service.get_info(filter_query, user)
