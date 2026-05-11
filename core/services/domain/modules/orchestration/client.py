from typing import List, Optional

from core.common.enum import ProviderEnum
from core.conf import settings
from core.services.domain.modules.base_client import StaticTokenClient


class OrchestrationClient(StaticTokenClient):
    type_: ProviderEnum = ProviderEnum.ORCHESTRATION
    BASE_URL = settings.ORCHESTRATION_API_BASE_URL  # type: ignore

    def process_data(self, data, *args, **kwargs):
        return data

    def send_email(
        self,
        users: List[int],
        subject: str,
        message: Optional[str] = "",
        html_message: Optional[str] = "",
    ):
        if not message and not html_message:
            raise ValueError("One of 'message' and 'html_message' is required.")
        data = {
            "users": users,
            "subject": subject,
        }
        if message:
            data["message"] = message
        if html_message:
            data["html_message"] = html_message
        response = self.request(
            method="POST",
            url="/api/v1/email/send_message/",
            json=data,
            headers=self.headers,
        )
        return response

    def get_files(self, pks: List[str]):
        return self.send_request(
            method="GET",
            url="/api/v1/files?idIn=" + ",".join(pks),
            headers=self.headers,
        )

    def get_user(self, pk):
        return self.request(
            method="GET", url=f"/api/v1/users/{pk}/", headers=self.headers
        )
