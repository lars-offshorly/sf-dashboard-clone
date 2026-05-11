from sqlalchemy.orm import Session
from sqlalchemy import text

from core.commands.templates import migrate
from core.listener.serializers.orchestration import OrganizationCreatedSerializer
from core.repository.organization import OrganizationRepository
from core.services import BaseService
from core.util.tenant_utils import create_tenant_schema


class OrganizationService(BaseService):
    def handle_organization_created_updated(
        self, schema: OrganizationCreatedSerializer
    ):
        instance = self.filter_by_dict(
            {"id": schema.id, "schema_name": schema.schema_name}
        ).first()
        if instance:
            return self._repository.update(schema.id, schema)

        instance = self.add(schema)

        try:
            create_tenant_schema(instance, self._repository.session)
            with self._repository.session.tenant_context(
                instance
            ) as organization_session:
                migrate(session=organization_session)
        except Exception as e:
            self._repository.delete_by_id(instance.id)
            raise e

        return self._repository.update_attr(instance.id, "ready", True)


def get_organization_service(session: Session) -> OrganizationService:
    organization_repository = OrganizationRepository(session)
    return OrganizationService(organization_repository)
