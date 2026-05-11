from fastapi import status

from core.exceptions import HTTPException
from core.services.domain.application.factory import DashboardClientFactory


class HrHubService:
    def get_info(self, schema, user):
        try:
            client_cls = DashboardClientFactory.get_client_from_type(schema.type_)
            client = client_cls(token=user.token)

            response = client.process_data(schema)

        except Exception as e:
            raise HTTPException(
                detail=f"Provider not found '{schema.type_.value}' with this type ",
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        else:
            return response
