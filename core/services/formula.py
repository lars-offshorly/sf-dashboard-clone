from typing import Literal

from fastapi import Depends

from core.common.enum import WidgetFormulaTypes
from core.dto.request.dataset import DatasetIdsDto
from core.dto.request.formula import (
    FilterFormulaDto,
    FilterFormulaForWidgetTemplateDto,
    FormulaForWidgetTemplateRequestDto,
    FormulaRequestDto,
    UpdateFormulaDto,
)
from core.dto.request.widget_activity import WidgetActivityRequestDto
from core.exceptions import ValidationError
from core.models.commons.database import get_db
from core.models.widget_activity import WidgetActivityTypes
from core.repository import (
    DatasetRepository,
    WidgetRepository,
    DashboardRepository,
    DashboardUserRepository,
)
from core.repository.edit_session import EditSessionRepository
from core.repository.formula import FormulaRepository
from core.repository.widget_activity import WidgetActivityRepository
from core.services.base_service import BaseService
from core.util.utils import requires_patch


class FormulaService(BaseService):
    def __init__(
        self,
        formula_repository: FormulaRepository,
        dataset_repository: DatasetRepository,
        widget_repository: WidgetRepository,
        dashboard_repository: DashboardRepository,
        edit_session_repository: EditSessionRepository,
        dashboard_user_repository: DashboardUserRepository,
        widget_activity_repository: WidgetActivityRepository,
    ):
        self.formula_repository = formula_repository
        self.dataset_repository = dataset_repository
        self.widget_repository = widget_repository
        self.dashboard_repository = dashboard_repository
        self.edit_session_repository = edit_session_repository
        self.dashboard_user_repository = dashboard_user_repository
        self.widget_activity_repository = widget_activity_repository
        super().__init__(formula_repository)

    def set_formula(self, schema):
        dataset_ids = set()
        for item in schema.formula:
            if item.type_ == WidgetFormulaTypes.DATASET:
                try:
                    dataset_ids.add(int(item.value))
                except ValueError:
                    raise ValidationError(detail="Invalid dataset ID type in formula.")
        datasets = self.dataset_repository.filter(
            DatasetIdsDto(
                id__in=list(dataset_ids),
                user_id=schema.user_id,
                widget_id=schema.widget_id,
            )
        ).all()
        if len(datasets) != len(dataset_ids):
            raise ValidationError(detail="Invalid dataset IDs in formula.")
        formula_items = []
        for item in schema.formula:
            formula_items.append(
                FormulaRequestDto(
                    type_=item.type_,
                    value=item.value,
                    order=item.order,
                    widget_id=schema.widget_id,
                    created_by=schema.user_id,
                )
            )
        self.formula_repository.bulk_create(formula_items)

        added_formulas = self.filter_by_dict(
            {
                "widget_id": schema.widget_id,
                "order__in": [formula_item.order for formula_item in formula_items],
            }
        ).all()
        self.widget_activity_repository.bulk_create(
            self.widget_activity_repository.create_formula_item_activity_schemas(
                formulas=added_formulas,
                user_id=schema.user_id,
                action="added",
                datasets_map={x.id: x for x in datasets},
            )
        )

        return self.get_list(FilterFormulaDto(widget_id=schema.widget_id))

    def set_formula_for_widget_template(self, schema):
        dataset_ids = set()
        for item in schema.formula:
            if item.type_ == WidgetFormulaTypes.DATASET:
                try:
                    dataset_ids.add(int(item.value))
                except ValueError:
                    raise ValidationError(detail="Invalid dataset ID type in formula.")
        if self.dataset_repository.filter_by_dict(
            {
                "id__in": list(dataset_ids),
                "user_id": schema.user_id,
                "widget_template_id": schema.widget_template_id,
            }
        ).count() != len(dataset_ids):
            raise ValidationError(detail="Invalid dataset IDs in formula.")
        formula_items = []
        for item in schema.formula:
            formula_items.append(
                FormulaForWidgetTemplateRequestDto(
                    type_=item.type_,
                    value=item.value,
                    order=item.order,
                    widget_template_id=schema.widget_template_id,
                    created_by=schema.user_id,
                )
            )
        self.formula_repository.bulk_create(formula_items)
        return self.get_list(
            FilterFormulaForWidgetTemplateDto(
                widget_template_id=schema.widget_template_id
            )
        )

    def update_formula_item(self, id_, schema, user_id):
        old_formula = self.get_by_id(id_)
        old_formula_dict = UpdateFormulaDto.from_orm(old_formula).dict()
        new_formula_dict = schema.dict()
        if requires_patch(old_formula_dict, new_formula_dict):
            new_formula = self.patch(id_, schema)
            self.widget_activity_repository.create(
                WidgetActivityRequestDto(
                    widget_id=old_formula.widget_id,
                    actor_id=schema.updated_by,
                    activity_type=WidgetActivityTypes.formula_edited,
                    details={"formulaIds": [id_]},
                )
            )
            return new_formula
        return old_formula

    def add(self, schema):
        datasets = (
            self.dataset_repository.filter_by_dict(
                {
                    "id": int(schema.value),
                    "user_id": schema.created_by,
                    "widget_id": schema.widget_id,
                }
            ).all()
            if schema.type_ == WidgetFormulaTypes.DATASET
            else []
        )
        if schema.type_ == WidgetFormulaTypes.DATASET and not datasets:
            raise ValidationError(detail="Invalid datasetId in formula.")

        added_formula = super().add(schema)

        widget_activity = (
            self.widget_activity_repository.create_formula_item_activity_schemas(
                formulas=[added_formula],
                user_id=schema.created_by,
                action="added",
                datasets_map={x.id: x for x in datasets},
            )
        )
        self.widget_activity_repository.bulk_create(widget_activity)

        return added_formula

    def add_for_widget_template(self, schema):
        if (
            schema.type_ == WidgetFormulaTypes.DATASET
            and not self.dataset_repository.filter_by_dict(
                {
                    "id": int(schema.value),
                    "user_id": schema.created_by,
                    "widget_template_id": schema.widget_template_id,
                }
            ).count()
        ):
            raise ValidationError(detail="Invalid dataset ID in formula.")
        return super().add(schema)

    def delete_formula_item(self, id_, user_id):
        formula_item = self.get_by_id(id_)

        datasets_map = {}
        if formula_item.type_ == WidgetFormulaTypes.DATASET:
            datasets_map = {
                x.id: x
                for x in self.dataset_repository.filter_by_dict(
                    {"id": int(formula_item.value)}
                )
            }

        widget_activity = (
            self.widget_activity_repository.create_formula_item_activity_schemas(
                formulas=[formula_item],
                user_id=user_id,
                action="deleted",
                datasets_map=datasets_map,
            )
        )
        self.widget_activity_repository.bulk_create(widget_activity)

        return self.remove_by_id(id_)

    def delete_formula(self, schema, user_id):
        if len(
            self.formula_repository.filter_by_dict(
                {"id__in": schema.ids, "created_by": user_id}
            ).all()
        ) != len(schema.ids):
            raise ValidationError(detail="Array contains wrong values.")

        formula_item = self.formula_repository.filter_by_dict(
            {"id__in": schema.ids}
        ).first()
        if formula_item:
            self.widget_activity_repository.create(
                WidgetActivityRequestDto(
                    activity_type=WidgetActivityTypes.formula_deleted,
                    actor_id=user_id,
                    widget_id=formula_item.widget_id,
                    details={"formulaIds": schema.ids},
                )
            )

        self.formula_repository.bulk_delete(schema.ids)


def get_formula_service(db=Depends(get_db)):
    formula_repository = FormulaRepository(db)
    dataset_repository = DatasetRepository(db)
    widget_repository = WidgetRepository(db)
    dashboard_repository = DashboardRepository(db)
    dashboard_user_repository = DashboardUserRepository(db)
    edit_session_repository = EditSessionRepository(db)
    widget_activity_repository = WidgetActivityRepository(db)
    return FormulaService(
        formula_repository=formula_repository,
        dataset_repository=dataset_repository,
        widget_repository=widget_repository,
        dashboard_repository=dashboard_repository,
        dashboard_user_repository=dashboard_user_repository,
        edit_session_repository=edit_session_repository,
        widget_activity_repository=widget_activity_repository,
    )
