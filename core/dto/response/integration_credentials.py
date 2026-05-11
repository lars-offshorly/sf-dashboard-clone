from core.common.enum import Integrations
from core.dto import BaseDto


class IntegrationCredentialsResponseDto(BaseDto):
    id: int
    integration: Integrations
