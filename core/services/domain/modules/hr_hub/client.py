from core.common.enum import ProviderEnum
from core.conf import settings
from core.services.domain.modules.base_client import BaseClient


class HRHubClient(BaseClient):
    type_: ProviderEnum = ProviderEnum.HR_HUB
    BASE_URL: str = settings.HR_HUB_API_BASE_URL  # type: ignore

    def process_data(self, data, *args, **kwargs):
        return data
