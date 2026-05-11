from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException

from core.dto.base.dto import UrlDto
from core.dto.common.user import User
from core.dto.request.salesforce import (
    SalesforceSOQLReportsDto,
    SalesforceCallbackDto,
)
from core.dto.response.integration_credentials import IntegrationCredentialsResponseDto
from core.dto.response.salesforce import SalesforceSOQLReportsResponseDto
from core.security.auth import is_authenticated
from core.security.permissions import is_dashboard_owner_or_shared
from core.services import DashboardService
from core.services.dashboard import get_dashboard_service
from core.services.salesforce import (
    SalesforceService,
    get_salesforce_service,
)

router = APIRouter(tags=["salesforce"])


@router.post("/salesforce-reports/")
async def soql_reports(
    schema: SalesforceSOQLReportsDto,
    service: SalesforceService = Depends(get_salesforce_service),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
    user=Depends(is_authenticated),
) -> SalesforceSOQLReportsResponseDto:
    is_dashboard_owner_or_shared(schema.dashboard_id, user, dashboard_service)
    return await service.get_soql_reports_for_dashboard(schema)


@router.get("/salesforce/authorization_url")
async def get_salesforce_authorization_url(
    user: User = Depends(is_authenticated),
    service: SalesforceService = Depends(get_salesforce_service),
    is_authenticated=Depends(is_authenticated),
) -> UrlDto:
    url = await service.get_authorization_url(user.id)
    return UrlDto(url=url)


@router.get("/salesforce/callback")
async def salesforce_oauth2_callback(
    schema: SalesforceCallbackDto = Depends(),
    service: SalesforceService = Depends(get_salesforce_service),
) -> IntegrationCredentialsResponseDto:
    # todo: add request host checking?
    return await service.oauth2_callback(schema)
