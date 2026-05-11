from typing import Any

from fastapi import Depends

from core.dto.request.dataset import UpdateDatasetDto
from core.dto.request.widget_activity import WidgetActivityRequestDto
from core.models import Dataset
from core.models.commons.database import get_db
from core.models.widget_activity import WidgetActivityTypes
from core.repository import (
    DatasetRepository,
    WidgetRepository,
    DashboardRepository,
    DashboardUserRepository,
)
from core.repository.edit_session import EditSessionRepository
from core.repository.widget_activity import WidgetActivityRepository
from core.services.base_service import BaseService
from core.services.background_tasks.leaderboard import (
    handle_leaderboard_datasets_changed,
)
from core.util.utils import requires_patch


class DatasetService(BaseService):
    def __init__(
        self,
        dataset_repository: DatasetRepository,
        widget_repository: WidgetRepository,
        dashboard_repository: DashboardRepository,
        dashboard_user_repository: DashboardUserRepository,
        edit_session_repository: EditSessionRepository,
        widget_activity_repository: WidgetActivityRepository,
    ):
        self.dataset_repository = dataset_repository
        self.widget_repository = widget_repository
        self.dashboard_repository = dashboard_repository
        self.dashboard_user_repository = dashboard_user_repository
        self.edit_session_repository = edit_session_repository
        self.widget_activity_repository = widget_activity_repository
        super().__init__(dataset_repository)

    def create_dataset(self, schema, background_tasks):
        dataset = self.add(schema)

        widget = dataset.widget
        if widget.is_leaderboard_root:
            background_tasks.add_task(
                handle_leaderboard_datasets_changed, self, widget.id
            )

        self.widget_activity_repository.create(
            self.widget_activity_repository.create_dataset_activity_schema(
                dataset=dataset,
                actor_id=schema.created_by,
                activity_type=WidgetActivityTypes.dataset_added,
            )
        )

        return dataset

    def update_dataset(self, id_: int, schema, background_tasks):
        old_dataset: Dataset = self.get_by_id(id_)
        old_dataset_dict = UpdateDatasetDto.from_orm(old_dataset).dict()
        new_dataset_dict = schema.dict()
        if requires_patch(
            old_dataset_dict, new_dataset_dict
        ):  # fe sends update request on each widget form submit
            new_dataset: Dataset = self.patch(id_, schema)
            widget = new_dataset.widget
            if widget.is_leaderboard_root:
                background_tasks.add_task(
                    handle_leaderboard_datasets_changed, self, widget.id
                )

            activities = [
                self.widget_activity_repository.create_dataset_activity_schema(
                    dataset=new_dataset,
                    actor_id=schema.updated_by,
                    activity_type=WidgetActivityTypes.dataset_edited,
                )
            ]
            activities.extend(
                self.widget_activity_repository.create_dataset_filters_activity_schemas(
                    widget_id=old_dataset.widget_id,  # type: ignore
                    dataset_id=id_,
                    old_dataset_dict=old_dataset_dict,
                    new_dataset_dict=new_dataset_dict,
                )
            )
            self.widget_activity_repository.bulk_create(
                [activity.dict() for activity in activities]
            )
            return new_dataset
        return old_dataset

    def delete_dataset(self, id_, background_tasks, user_id):
        dataset = self.dataset_repository.read_by_id(id_)
        if dataset.widget_template_id:
            return super().remove_by_id(id_)

        widget = dataset.widget
        self.remove_by_id(id_)
        if widget.is_leaderboard_root:
            background_tasks.add_task(
                handle_leaderboard_datasets_changed, self, widget.id
            )

        self.widget_activity_repository.create(
            self.widget_activity_repository.create_dataset_activity_schema(
                dataset=dataset,
                actor_id=user_id,
                activity_type=WidgetActivityTypes.dataset_deleted,
            )
        )


def get_dataset_service(db=Depends(get_db)):
    dataset_repository = DatasetRepository(db)
    widget_repository = WidgetRepository(db)
    dashboard_repository = DashboardRepository(db)
    dashboard_user_repository = DashboardUserRepository(db)
    edit_session_repository = EditSessionRepository(db)
    widget_activity_repository = WidgetActivityRepository(db)
    return DatasetService(
        dataset_repository=dataset_repository,
        widget_repository=widget_repository,
        dashboard_repository=dashboard_repository,
        dashboard_user_repository=dashboard_user_repository,
        edit_session_repository=edit_session_repository,
        widget_activity_repository=widget_activity_repository,
    )
