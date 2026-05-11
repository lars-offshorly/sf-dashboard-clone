from typing import Type

from core.common.enum import ProviderEnum
from core.services.domain.modules.base_client import BaseClient


class DashboardClientFactory:
    @staticmethod
    def get_client_from_type(type_: ProviderEnum) -> Type[BaseClient]:
        return {client.type_: client for client in BaseClient.__subclasses__()}[type_]
