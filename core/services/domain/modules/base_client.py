from abc import ABC, abstractmethod
from typing import Dict

from requests import Session

from core.common.enum import ProviderEnum


class BaseClient(Session, ABC):
    type_: ProviderEnum
    BASE_URL: str

    def __init__(self, token):
        self._token = token
        super().__init__()
        self.headers.update(self.get_default_headers())

    def get_default_headers(self) -> Dict[str, str]:
        return {
            "Content-Type": "application/json",
            "Accept": "*/*",
            "Authorization": f"Bearer {self._token}",
        }

    def request(self, method, url, *args, **kwargs):
        modified_url = self.BASE_URL + url

        return super().request(method, modified_url, *args, **kwargs)

    def send_request(self, method: str, url: str, **kwargs):
        response = self.request(method, url, **kwargs)  # type: ignore
        if not response.ok:
            raise Warning(
                f"Bad response from {response.url} ({response.status_code}): {response.json()}",
            )
        return response.json()

    @abstractmethod
    def process_data(self, data, *args, **kwargs):
        pass


class StaticTokenClient(BaseClient):
    def __init__(self, token: str, slug: str):
        super().__init__(token)
        self.headers.update({"x-organization": slug})
