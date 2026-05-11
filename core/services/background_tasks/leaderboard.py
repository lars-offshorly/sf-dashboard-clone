from core.common.enum import WidgetTypeIds
from core.dto.request.dataset import DatasetRequestDto
from core.dto.request.parameter import ParameterRequestDto


def handle_leaderboard_participants_added(service, widget_id, user_ids: list[int]):
    # todo: send notifications?
    pass


def handle_leaderboard_participants_removed(service, widget_id, user_ids: list[int]):
    leaderboard_subwidgets = service.widget_repository.filter_by_dict(
        {
            "type_id": WidgetTypeIds.LEADERBOARD,
            "parent_id": widget_id,
            "created_by__in": user_ids,
        },
    ).all()
    subwidgets_update_data = [
        {"id": subwidget.id, "parent_id": None} for subwidget in leaderboard_subwidgets
    ]
    if subwidgets_update_data:
        service.widget_repository.bulk_update(subwidgets_update_data)


def handle_leaderboard_settings_updated(service, new_settings_id: int):
    leaderboard_settings = service.widget_settings_repository.read_by_id(
        new_settings_id
    )
    leaderboard_subwidgets = service.widget_repository.filter_by_dict(
        {
            "parent_id": leaderboard_settings.widget_id,
            "type_id": WidgetTypeIds.LEADERBOARD,
        },
        eager=True,
    ).all()
    settings_update_data = []
    for subwidget in leaderboard_subwidgets:
        settings_update_data.append(
            {
                "id": subwidget.settings.id,
                "participants": leaderboard_settings.participants,
                "leaderboard_ranking_rule": leaderboard_settings.leaderboard_ranking_rule,
            }
        )
    if settings_update_data:
        service.widget_settings_repository.bulk_update(settings_update_data)


def handle_leaderboard_datasets_changed(service, widget_id: int):
    leaderboard_widget = service.widget_repository.read_by_id(widget_id, eager=True)
    leaderboard_subwidgets = service.widget_repository.filter_by_dict(
        {"type_id": WidgetTypeIds.LEADERBOARD, "parent_id": widget_id}
    ).all()
    if not leaderboard_subwidgets:
        return

    new_datasets = []
    for subwidget in leaderboard_subwidgets:
        new_subwidget_datasets = [
            DatasetRequestDto.from_orm(dataset)
            for dataset in leaderboard_widget.datasets
        ]
        for dataset in new_subwidget_datasets:
            dataset.created_by = subwidget.created_by
            dataset.updated_by = None
            dataset.widget_id = subwidget.id
            new_datasets.append(dataset)

    old_datasets = service.dataset_repository.filter_by_dict(
        {"widget_id__in": [x.id for x in leaderboard_subwidgets]}
    ).all()
    if old_datasets:
        service.dataset_repository.bulk_delete([x.id for x in old_datasets], force=True)

    if new_datasets:
        service.dataset_repository.bulk_create(new_datasets, batch_size=300)


def handle_leaderboard_removed(service, widget_id: int):
    leaderboard_subwidgets = service.widget_repository.filter_by_dict(
        {"type_id": WidgetTypeIds.LEADERBOARD, "parent_id": widget_id}
    ).all()
    subwidgets_update_data = [
        {"id": subwidget.id, "parent_id": None} for subwidget in leaderboard_subwidgets
    ]
    if subwidgets_update_data:
        service.widget_repository.bulk_update(subwidgets_update_data)


def handle_leaderboard_parameters_changed(service, widget_id: int):
    leaderboard_widget = service.widget_repository.read_by_id(widget_id, eager=True)
    leaderboard_subwidgets = service.widget_repository.filter_by_dict(
        {"type_id": WidgetTypeIds.LEADERBOARD, "parent_id": widget_id}
    ).all()
    if not leaderboard_subwidgets:
        return

    new_parameters = []
    for subwidget in leaderboard_subwidgets:
        new_subwidget_parameters = [
            ParameterRequestDto.from_orm(parameter)
            for parameter in leaderboard_widget.parameters
        ]
        for parameter in new_subwidget_parameters:
            parameter.created_by = subwidget.created_by
            parameter.updated_by = None
            parameter.widget_id = subwidget.id
            new_parameters.append(parameter)

    old_parameters = service.parameter_repository.filter_by_dict(
        {"widget_id__in": [x.id for x in leaderboard_subwidgets]}
    ).all()
    if old_parameters:
        service.parameter_repository.bulk_delete(
            [x.id for x in old_parameters], force=True
        )

    if new_parameters:
        service.parameter_repository.bulk_create(new_parameters, batch_size=300)
