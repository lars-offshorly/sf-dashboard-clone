import logging
from urllib.parse import urljoin

from fastapi import status, Depends

from httpx import AsyncClient

from core.conf import settings
from core.exceptions import NotAuthorizedError, HTTPException
from core.models.commons.database import get_db
from core.repository.integration_credentials import IntegrationCredentialsRepository
from core.util.tenant_utils import TenantSession

logger = logging.getLogger(__name__)


class SalesforceClient(AsyncClient):
    BASE_AUTHORIZATION_URL = "https://login.salesforce.com/services/oauth2/authorize"
    OBTAIN_TOKEN_URL = "https://login.salesforce.com/services/oauth2/token"
    REDIRECT_URL = urljoin(
        f"https://{settings.PROJECT_NAME}.{settings.DOMAIN}",
        "/api/v1/salesforce/callback/",
    )

    def __init__(
        self,
        integration_credentials_repository: IntegrationCredentialsRepository,
        *args,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)
        self.integration_credentials_repository = integration_credentials_repository
        self.instance_url = None

    async def initialize_client(self, integration_credentials_id: int):
        self.credentials = self.integration_credentials_repository.read_by_id(
            integration_credentials_id
        )
        self.headers.update(
            {"Authorization": f"Bearer {self.credentials.credentials['access_token']}"}
        )
        self.instance_url = self.credentials.credentials["instance_url"]

    async def send_request(self, method, url, **kwargs):
        modified_url = urljoin(self.instance_url, url)
        response = await self.request(method, modified_url, **kwargs)

        if response.status_code == status.HTTP_401_UNAUTHORIZED:
            await self._refresh_access_token()
            response = await self.request(method, modified_url, **kwargs)

        if response.status_code != status.HTTP_200_OK:
            raise HTTPException(
                detail="Salesforce connection error.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return response.json()

    async def send_soql_request(self, soql_query: str):
        return await self.send_request(
            method="get", url=f"/services/data/v57.0/query?q={soql_query}"
        )

    async def _refresh_access_token(self):
        token_data = {
            "grant_type": "refresh_token",
            "client_id": settings.SALESFORCE_CONSUMER_KEY,
            "client_secret": settings.SALESFORCE_CONSUMER_SECRET,
            "refresh_token": self.credentials.credentials["refresh_token"],
        }
        response = await self.request(
            method="post", url=self.OBTAIN_TOKEN_URL, data=token_data
        )
        if response.status_code != status.HTTP_200_OK:
            self.integration_credentials_repository.delete_by_id(self.credentials.id)
            logger.warning("Bad response from Salesforce: %s", response.json())
            raise NotAuthorizedError(
                detail="Salesforce refresh token is expired or invalid."
            )

        new_credentials = self.integration_credentials_repository.update_attr(
            self.credentials.id,
            "credentials",
            self.credentials.credentials | response.json(),
        )
        await self.initialize_client(new_credentials.id)


async def get_salesforce_client(
    db: TenantSession = Depends(get_db),
) -> SalesforceClient:
    integration_credentials_repository = IntegrationCredentialsRepository(db)
    salesforce_client = SalesforceClient(
        integration_credentials_repository=integration_credentials_repository
    )
    return salesforce_client
