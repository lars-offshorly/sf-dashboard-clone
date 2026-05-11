import asyncio
import base64
import json
from datetime import date

from urllib.parse import urlencode

from fastapi import Depends

from core.conf import settings, current_tenant_schema
from core.dto.request.integration_credentials import IntegrationCredentialsDto
from core.dto.request.salesforce import (
    SalesforceCallbackDto,
    SalesforceSOQLReportsDto,
    CompositeSOQLDto,
)
from core.dto.response.salesforce import SalesforceSOQLReportsResponseDto
from core.exceptions import NotFoundError, ValidationError
from core.models.commons.database import get_db
from core.repository import (
    WidgetRepository,
    DashboardRepository,
)
from core.repository.integration_credentials import IntegrationCredentialsRepository
from core.services.integrations.salesforce.client import (
    SalesforceClient,
    get_salesforce_client,
)

from core.services.integrations.salesforce.queries import WIDGET_UID_TO_QUERY_MAP
from core.util.tenant_utils import get_cached_organization, TenantSession


class SalesforceService:
    def __init__(
        self,
        widget_repository: WidgetRepository,
        dashboard_repository: DashboardRepository,
        integration_credentials_repository: IntegrationCredentialsRepository,
        salesforce_client: SalesforceClient,
    ):
        self.widget_repository = widget_repository
        self.dashboard_repository = dashboard_repository
        self.integration_credentials_repository = integration_credentials_repository
        self.salesforce_client = salesforce_client

    async def oauth2_callback(self, schema: SalesforceCallbackDto):
        state = self._get_decoded_auth_url_state(schema.state)
        organization_id, user_id = state["organization_id"], state["user_id"]
        # todo: clarify requirements if this functionality is needed for non-sourcefit organizations and replace the .env credentials with db approach.
        token_data = {
            "grant_type": "authorization_code",
            "client_id": settings.SALESFORCE_CONSUMER_KEY,
            "client_secret": settings.SALESFORCE_CONSUMER_SECRET,
            "redirect_uri": SalesforceClient.REDIRECT_URL,
            "code": schema.code,
        }
        credentials = await self.salesforce_client.send_request(
            "post",
            SalesforceClient.OBTAIN_TOKEN_URL,
            data=token_data,
        )
        organization = get_cached_organization(
            self.widget_repository.session, id_=organization_id
        )
        with self.widget_repository.session.schema_context(organization.schema_name):
            return self.integration_credentials_repository.create(
                IntegrationCredentialsDto(
                    created_by=int(schema.state), credentials=credentials
                )
            )

    async def get_authorization_url(self, user_id: int) -> str:
        state = self._get_encoded_auth_url_state(user_id)
        auth_params = {
            "response_type": "code",
            "client_id": settings.SALESFORCE_CONSUMER_KEY,
            "redirect_uri": SalesforceClient.REDIRECT_URL,
            "scope": "api refresh_token",
            "state": state,
        }
        encoded_auth_params = urlencode(auth_params)
        return SalesforceClient.BASE_AUTHORIZATION_URL + "?" + encoded_auth_params

    def _get_encoded_auth_url_state(self, user_id: int) -> str:
        state_info = {
            "user_id": user_id,
            "organization_id": get_cached_organization(
                self.widget_repository.session, schema_name=current_tenant_schema.get()
            ),
        }
        state = base64.urlsafe_b64encode(json.dumps(state_info).encode()).decode()
        return state

    def _get_decoded_auth_url_state(self, state: str) -> dict:
        try:
            state = base64.urlsafe_b64decode(state.encode()).decode()
            return json.loads(state)
        except Exception:
            raise ValidationError(detail="Invalid callback state.")

    async def get_soql_reports_for_dashboard(
        self, schema: SalesforceSOQLReportsDto
    ) -> SalesforceSOQLReportsResponseDto:
        await self.initialize_salesforce_client_from_dashboard(schema.dashboard_id)

        filter_dict = {
            "dashboard_id": schema.dashboard_id,
            "widget_template_uid__ne": None,
        } | ({"id__in": schema.widget_ids} if schema.widget_ids else {})

        widgets_w_soql = [
            widget
            for widget in self.widget_repository.filter_by_dict(filter_dict).all()
            if WIDGET_UID_TO_QUERY_MAP.get(widget.widget_template_uid.value)
        ]
        soql_responses = await asyncio.gather(
            *[
                self.get_soql_report(
                    WIDGET_UID_TO_QUERY_MAP[widget.widget_template_uid.value],
                    schema.start_date,
                    schema.end_date,
                )
                for widget in widgets_w_soql
            ]
        )
        widget_id_to_response = {
            widget.id: response
            for widget, response in zip(widgets_w_soql, soql_responses)
            if response
        }

        return SalesforceSOQLReportsResponseDto.parse_obj(
            {"widget_responses": widget_id_to_response}
        )

    async def get_soql_report(
        self, soql: str | CompositeSOQLDto, start_date: date, end_date: date
    ):
        if isinstance(soql, CompositeSOQLDto):
            soql_responses = await asyncio.gather(
                *[
                    self.get_soql_report(query, start_date, end_date)
                    for query in soql.queries
                ]
            )
            return soql.function(*soql_responses)

        soql_response = await self.salesforce_client.send_soql_request(
            self.get_formatted_soql(soql, start_date, end_date)
        )
        records = soql_response.get("records", [])
        is_numeric_report_response = len(records) == 1 and "value" in records[0]
        if is_numeric_report_response:
            # handle response for numeric widgets
            return records[0]
        return records

    async def initialize_salesforce_client_from_dashboard(self, dashboard_id: int):
        integration_credentials_id = self.dashboard_repository.read_by_id(
            dashboard_id
        ).integration_credentials_id

        if not integration_credentials_id:
            raise NotFoundError(
                detail="Dashboard does not have Integration Credentials"
            )

        await self.salesforce_client.initialize_client(integration_credentials_id)

    def get_formatted_soql(self, soql: str, start_date: date, end_date: date) -> str:
        soql = " ".join(soql.split())
        format_kwargs = {
            "start_datetime": start_date.strftime("%Y-%m-%dT00:00:00Z"),
            "end_datetime": end_date.strftime("%Y-%m-%dT00:00:00Z"),
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
        }
        return soql.format(**format_kwargs)


async def get_salesforce_service(
    db: TenantSession = Depends(get_db),
    salesforce_client: SalesforceClient = Depends(get_salesforce_client),
):
    widget_repository = WidgetRepository(db)
    dashboard_repository = DashboardRepository(db)
    integration_credentials_repository = IntegrationCredentialsRepository(db)
    return SalesforceService(
        widget_repository=widget_repository,
        dashboard_repository=dashboard_repository,
        integration_credentials_repository=integration_credentials_repository,
        salesforce_client=salesforce_client,
    )
