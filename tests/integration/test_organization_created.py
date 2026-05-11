import pytest

from core.exceptions import DuplicatedError
from core.listener.serializers.orchestration import OrganizationCreatedSerializer
from core.models import DashboardTemplate, Organization
from core.util.tenant_utils import schema_exists
from core.services.organization import get_organization_service


class TestOrganizationCreated:
    @pytest.fixture
    def public_org(self, db_session):
        org = Organization(id=1, schema_name="public", name="public", slug="public")
        db_session.add(org)
        db_session.commit()
        return org

    def test_organization_created_success(self, db_session):
        service = get_organization_service(db_session)
        serializer = OrganizationCreatedSerializer(
            id=2, schema_name="second", slug="second", name="second"
        )
        organization = service.handle_organization_created_updated(serializer)
        assert schema_exists(db_session, serializer.schema_name)
        with db_session.tenant_context(organization):
            assert db_session.query(DashboardTemplate).count()

    def test_organization_created_with_existing_schema_name_fail(
        self, db_session, public_org
    ):
        serializer = OrganizationCreatedSerializer(
            name="second", schema_name=public_org.schema_name, slug="second", id=2
        )
        service = get_organization_service(db_session)
        with pytest.raises(DuplicatedError):
            service.handle_organization_created_updated(serializer)
