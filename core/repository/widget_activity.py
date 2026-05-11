from typing import Any, Literal, List, Iterable, Union, Optional


from core.common.enum import WidgetFormulaTypes
from core.dto.request.widget_activity import WidgetActivityRequestDto
from core.models import Widget, Parameter, Dataset, Formula, BonusTrigger
from core.models.widget_activity import WidgetActivity, WidgetActivityTypes
from core.repository.base_repository import BaseRepository
from core.util.tenant_utils import TenantSession


class WidgetActivityRepository(BaseRepository):
    def __init__(self, db: TenantSession):
        super().__init__(db, WidgetActivity)

    def create_bonus_trigger_activity_schema(
        self,
        bonus_trigger: BonusTrigger,
        actor_id: int,
        activity_type: Union[
            Literal[WidgetActivityTypes.bonus_trigger_added],
            Literal[WidgetActivityTypes.bonus_trigger_deleted],
            Literal[WidgetActivityTypes.bonus_trigger_deleted],
        ],
    ):
        return WidgetActivityRequestDto(
            widget_id=bonus_trigger.widget_id,  # type: ignore
            actor_id=actor_id,
            activity_type=activity_type,
            details={
                "bonusTriggerId": bonus_trigger.id,
                "bonusTriggerType": bonus_trigger.type.value,
            },
        )

    def create_widget_added_activity_schema(
        self, widget: Widget
    ) -> WidgetActivityRequestDto:
        return WidgetActivityRequestDto(
            widget_id=widget.id,  # type: ignore
            activity_type=WidgetActivityTypes.widget_added,
            actor_id=widget.created_by,  # type: ignore
        )

    def create_widget_settings_edited_activity_schema(
        self, widget: Widget, actor_id: Optional[int] = None
    ) -> WidgetActivityRequestDto:
        return WidgetActivityRequestDto(
            widget_id=widget.id,  # type: ignore
            actor_id=actor_id or widget.settings.updated_by,
            activity_type=WidgetActivityTypes.settings_edited,
        )

    def create_widget_edited_activity_schema(
        self, widget: Widget, actor_id: Optional[int] = None
    ) -> WidgetActivityRequestDto:
        return WidgetActivityRequestDto(
            widget_id=widget.id,  # type: ignore
            actor_id=actor_id or widget.updated_by,  # type: ignore
            activity_type=WidgetActivityTypes.widget_edited,
        )

    def create_parameter_activity_schema(
        self,
        parameter: Parameter,
        actor_id: int,
        activity_type: Union[
            Literal[WidgetActivityTypes.parameter_added],
            Literal[WidgetActivityTypes.parameter_edited],
            Literal[WidgetActivityTypes.parameter_deleted],
        ],
    ) -> WidgetActivityRequestDto:
        return WidgetActivityRequestDto(
            widget_id=parameter.widget_id,  # type: ignore
            actor_id=actor_id,
            activity_type=activity_type,
            details={
                "parameterId": parameter.id,
                "name": parameter.display_name or parameter.name,
            },
        )

    def create_dataset_activity_schema(
        self,
        dataset: Dataset,
        actor_id: int,
        activity_type: Union[
            Literal[WidgetActivityTypes.dataset_added],
            Literal[WidgetActivityTypes.dataset_edited],
            Literal[WidgetActivityTypes.dataset_deleted],
        ],
    ) -> WidgetActivityRequestDto:
        return WidgetActivityRequestDto(
            widget_id=dataset.widget_id,  # type: ignore
            actor_id=actor_id or dataset.updated_by,  # type: ignore
            activity_type=activity_type,
            details={"datasetId": dataset.id, "name": dataset.name},
        )

    def create_formula_item_activity_schemas(
        self,
        formulas: Iterable[Formula],
        user_id: int,
        action: Literal["added", "deleted"],
        datasets_map: dict[int, Dataset] | None = None,
    ) -> List[WidgetActivityRequestDto]:
        datasets_map = datasets_map or {}
        formula_type_to_widget_activity_type = {
            (
                WidgetFormulaTypes.DATASET,
                "added",
            ): WidgetActivityTypes.formula_variable_added,
            (
                WidgetFormulaTypes.NUMBER,
                "added",
            ): WidgetActivityTypes.formula_number_added,
            (
                WidgetFormulaTypes.OPERATOR,
                "added",
            ): WidgetActivityTypes.formula_operator_added,
            (
                WidgetFormulaTypes.DATASET,
                "deleted",
            ): WidgetActivityTypes.formula_variable_deleted,
            (
                WidgetFormulaTypes.NUMBER,
                "deleted",
            ): WidgetActivityTypes.formula_number_deleted,
            (
                WidgetFormulaTypes.OPERATOR,
                "deleted",
            ): WidgetActivityTypes.formula_operator_deleted,
        }
        widget_activities = []
        for formula in formulas:
            activity_type = formula_type_to_widget_activity_type[formula.type_, action]  # type: ignore
            name = formula.value
            if (
                activity_type
                in [
                    WidgetActivityTypes.formula_variable_deleted,
                    WidgetActivityTypes.formula_variable_added,
                ]
                and int(name) in datasets_map
            ):
                dataset = datasets_map[int(name)]
                name = dataset.name
            widget_activity = WidgetActivityRequestDto(
                widget_id=formula.widget_id,  # type: ignore
                actor_id=user_id,
                activity_type=activity_type,
                details={"name": name},
            )
            widget_activities.append(widget_activity)
        return widget_activities

    def create_dataset_filters_activity_schemas(
        self,
        widget_id: int,
        dataset_id: int,
        old_dataset_dict: dict[str, Any],
        new_dataset_dict: dict[str, Any],
    ) -> List[WidgetActivityRequestDto]:
        old_dataset_filters = (old_dataset_dict.get("filters") or {}).get("items", [])
        new_dataset_filters = (new_dataset_dict.get("filters") or {}).get("items", [])

        old_dataset_filter_name_to_value = {
            x.get("type"): x for x in old_dataset_filters
        }
        new_dataset_filter_name_to_value = {
            x.get("type"): x for x in new_dataset_filters
        }

        activities_added = [
            WidgetActivityRequestDto(
                widget_id=widget_id,
                actor_id=new_dataset_dict["updated_by"],
                activity_type=WidgetActivityTypes.filter_added,
                details={
                    "datasetId": dataset_id,
                    "name": new_dataset_dict["name"],
                    "filterName": new_dataset_filter_name,
                    "filterValue": new_dataset_filter_name_to_value[
                        new_dataset_filter_name
                    ].get("value"),
                },
            )
            for new_dataset_filter_name in set(new_dataset_filter_name_to_value.keys())
            - set(old_dataset_filter_name_to_value.keys())
        ]

        activities_deleted = [
            WidgetActivityRequestDto(
                widget_id=widget_id,
                actor_id=new_dataset_dict["updated_by"],
                activity_type=WidgetActivityTypes.filter_deleted,
                details={
                    "datasetId": dataset_id,
                    "name": new_dataset_dict["name"],
                    "filterName": old_dataset_filter_name,
                    "filterValue": old_dataset_filter_name_to_value[
                        old_dataset_filter_name
                    ],
                },
            )
            for old_dataset_filter_name in set(old_dataset_filter_name_to_value.keys())
            - set(new_dataset_filter_name_to_value.keys())
        ]

        activities_edited = [
            WidgetActivityRequestDto(
                widget_id=widget_id,
                actor_id=new_dataset_dict["updated_by"],
                activity_type=WidgetActivityTypes.filter_edited,
                details={
                    "datasetId": dataset_id,
                    "name": new_dataset_dict["name"],
                    "filterName": edited_dataset_filter_name,
                    "filterValue": new_dataset_filter_name_to_value[
                        edited_dataset_filter_name
                    ],
                    "filterValueOld": old_dataset_filter_name_to_value[
                        edited_dataset_filter_name
                    ],
                },
            )
            for edited_dataset_filter_name in set(
                new_dataset_filter_name_to_value.keys()
            ).intersection(set(old_dataset_filter_name_to_value.keys()))
            if new_dataset_filter_name_to_value[edited_dataset_filter_name].get("value")
            != old_dataset_filter_name_to_value[edited_dataset_filter_name].get("value")
        ]

        return [*activities_added, *activities_edited, *activities_deleted]
