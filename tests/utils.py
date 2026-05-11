import pytest

from core.models import Organization


class IntegrationTest:
    URL: str

    @pytest.fixture(autouse=True, scope="function")
    def default_organization(self, db_session):
        org = Organization(
            id=1, name="sourcefit", schema_name="public", slug="public", ready=True
        )
        db_session.add(org)
        db_session.commit()
