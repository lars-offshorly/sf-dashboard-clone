from typing import Union, Optional, Callable

from fastapi import Depends

from core.dto.common.user import User
from core.dto.request.bonus_trigger import FilterBonusTriggerDto, BonusTriggerRequestDto
from core.dto.request.dashboard import DashboardRequestDto
from core.dto.request.dataset import (
    DatasetRequestDto,
    DatesetForWidgetTemplateRequestDto,
    FilterDatasetDto,
    FilterDatasetForWidgetTemplate,
)
from core.dto.request.edit_session import FilterEditSessionDto
from core.dto.request.formula import (
    FilterFormulaDto,
    FilterFormulaForWidgetTemplateDto,
    FormulaForWidgetTemplateRequestDto,
    FormulaRequestDto,
    SetFormulaForWidgetTemplate,
    SetFormulaRequestDto,
)
from core.dto.request.parameter import (
    FilterParameterDto,
    FilterParameterForWidgetTemplateDto,
    ParameterForWidgetTemplateRequestDto,
    ParameterRequestDto,
)
from core.dto.request.widget import FilterWidgetDto, WidgetRequestDto
from core.dto.request.widget_template import WidgetTemplateRequestDto
from core.exceptions import PermissionDenied
from core.models.dashboard_user import (
    DashboardTypes,
    SharedDashboardStatuses,
    SharedDashboardRoles,
)
from core.security.auth import is_authenticated
from core.services.bonus_trigger import BonusTriggerService, get_bonus_trigger_service
from core.services.dashboard import DashboardService, get_dashboard_service
from core.services.dashboard_template import (
    DashboardTemplateService,
    get_dashboard_template_service,
)
from core.services.dataset import DatasetService, get_dataset_service
from core.services.folder import FolderService, get_folder_service
from core.services.formula import FormulaService, get_formula_service
from core.services.integration_credentials import (
    IntegrationCredentialsService,
    get_integration_credentials_service,
)
from core.services.parameter import ParameterService, get_parameter_service
from core.services.widget import WidgetService, get_widget_service
from core.services.widget_template import (
    WidgetTemplateService,
    get_widget_template_service,
)
from core.util.permissions import has_dashboard_permissions


def has_permission(
    intent: str,
    instance: str,
    scope: Optional[str] = None,
) -> Callable[[User], bool]:
    def inner(
        user: User = Depends(is_authenticated),
    ) -> bool:
        permission = f"{intent} {instance}"

        if permission not in user.role_permissions:
            raise PermissionDenied

        if scope and user.role_permissions[permission] != scope:
            raise PermissionDenied

        return True

    return inner


def is_dashboard_owner(
    pk: int,
    user: User = Depends(is_authenticated),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
):
    """Is given user owner of given dashboard"""
    dashboard = dashboard_service.dashboard_repository.read_by_id(pk)
    if dashboard.created_by != user.id:
        raise PermissionDenied
    return True


def is_dashboard_owner_or_member(
    pk: int,
    user: User = Depends(is_authenticated),
    service: Union[
        DashboardService,
        ParameterService,
        DatasetService,
        WidgetService,
        FormulaService,
    ] = Depends(get_dashboard_service),
):
    dashboard = service.dashboard_repository.read_by_id(pk)
    if service.dashboard_user_repository.filter_by_dict(
        {
            "dashboard_id": dashboard.id,
            "user_id": user.id,
            "role__in": [SharedDashboardRoles.OWNER, SharedDashboardRoles.MEMBER],
        }
    ).count():
        return True
    raise PermissionDenied(
        detail="User doesn't have owner or member role for this dashboard."
    )


def is_edit_session_dashboard_editor(
    pk: int,
    user: User = Depends(is_authenticated),
    service: Union[
        DashboardService,
        ParameterService,
        DatasetService,
        WidgetService,
        FormulaService,
    ] = Depends(get_dashboard_service),
):
    dashboard = service.dashboard_repository.read_by_id(pk)
    if (
        service.dashboard_user_repository.filter_by_dict({"dashboard_id": pk}).count()
        == 1
    ):
        return True
    if service.edit_session_repository.filter_by_dict(
        {"editor_id": user.id, "dashboard_id": dashboard.id}
    ).count():
        return True
    raise PermissionDenied(detail="Dashboard is being edited by other user.")


def is_edit_session_widget_dataset_editor(
    dataset: DatasetRequestDto,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(dataset.widget_id)
    return is_edit_session_dashboard_editor(widget.dashboard_id, user, widget_service)


def is_edit_session_dataset_editor(
    pk: int,
    user: User = Depends(is_authenticated),
    dataset_service: DatasetService = Depends(get_dataset_service),
):
    dataset = dataset_service.dataset_repository.read_by_id(pk, eager=True)
    return is_edit_session_dashboard_editor(
        dataset.widget.dashboard_id, user, dataset_service
    )


def is_edit_session_widget_editor(
    pk: int,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(pk, eager=True)
    return is_edit_session_dashboard_editor(widget.dashboard_id, user, widget_service)


def is_edit_session_formula_editor(
    pk: int,
    user: User = Depends(is_authenticated),
    formula_service: FormulaService = Depends(get_formula_service),
):
    formula = formula_service.formula_repository.read_by_id(pk, eager=True)
    return is_edit_session_dashboard_editor(
        formula.widget.dashboard_id, user, formula_service
    )


def is_edit_session_widget_dashboard_editor(
    widget: WidgetRequestDto,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    return is_edit_session_dashboard_editor(widget.dashboard_id, user, widget_service)


def is_edit_session_parameter_editor(
    pk: int,
    user: User = Depends(is_authenticated),
    parameter_service: ParameterService = Depends(get_parameter_service),
):
    parameter = parameter_service.parameter_repository.read_by_id(pk, eager=True)
    return is_edit_session_dashboard_editor(
        parameter.widget.dashboard_id, user, parameter_service
    )


def is_edit_session_widget_parameter_editor(
    parameter: ParameterRequestDto,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(parameter.widget_id)
    return is_edit_session_dashboard_editor(widget.dashboard_id, user, widget_service)


def is_dashboard_owner_or_shared(
    pk: int,
    user: User = Depends(is_authenticated),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
):
    """Is given dashboard belongs to or shared to given user"""
    dashboard = dashboard_service.dashboard_repository.read_by_id(pk)
    if dashboard_service.dashboard_user_repository.filter_by_dict(
        {"dashboard_id": dashboard.id, "user_id": user.id}
    ).all():
        return True
    raise PermissionDenied


def is_dashboard_edit_session_owner_or_shared(
    filter_query: FilterEditSessionDto = Depends(),
    user: User = Depends(is_authenticated),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
):
    dashboard_ids = set(filter_query.dashboard_id__in)
    dashboard_users = (
        dashboard_service.dashboard_user_repository.filter_by_dict(
            {"dashboard_id__in": dashboard_ids, "user_id": user.id}
        )
        .distinct(dashboard_service.dashboard_user_repository.model.dashboard_id)
        .count()
    )
    if dashboard_users == len(dashboard_ids):
        return True
    raise PermissionDenied


def is_shared_dashboard(
    pk: int,
    user: User = Depends(is_authenticated),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
):
    # todo check if user accepted shared dashboard
    dashboard = dashboard_service.dashboard_repository.read_by_id(pk)
    if dashboard_service.dashboard_user_repository.filter_by_dict(
        {
            "dashboard_id": dashboard.id,
            "user_id": user.id,
            "type_": DashboardTypes.SHARED_TO_ME,
        }
    ).all():
        return True
    raise PermissionDenied


def is_invited_user(
    pk: int,
    user: User = Depends(is_authenticated),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
):
    dashboard = dashboard_service.dashboard_repository.read_by_id(pk)
    if dashboard_service.dashboard_user_repository.filter_by_dict(
        {
            "dashboard_id": dashboard.id,
            "user_id": user.id,
            "type_": DashboardTypes.SHARED_TO_ME,
            "status": SharedDashboardStatuses.PENDING,
        }
    ).all():
        return True
    raise PermissionDenied


def is_folder_owner(
    pk: int,
    user: User = Depends(is_authenticated),
    folder_service: FolderService = Depends(get_folder_service),
):
    folder = folder_service.folder_repository.read_by_id(pk)
    if folder.created_by != user.id:
        raise PermissionDenied
    return True


def is_dashboard_folder_owner(
    dashboard: DashboardRequestDto,
    user: User = Depends(is_authenticated),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
):
    if (
        dashboard.folder_id
        and dashboard_service.folder_repository.read_by_id(
            dashboard.folder_id
        ).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Folder does not belong to user.")
    return True


def is_widget_formula_owner_or_dashboard_member(
    formula: Union[FormulaRequestDto, SetFormulaRequestDto],
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(formula.widget_id)
    return is_dashboard_owner_or_member(widget.dashboard_id, user, widget_service)


def is_edit_session_widget_formula_editor(
    formula: Union[FormulaRequestDto, SetFormulaRequestDto],
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(formula.widget_id)
    return is_edit_session_dashboard_editor(widget.dashboard_id, user, widget_service)


def is_widget_dataset_owner_or_dashboard_member(
    dataset: Union[DatasetRequestDto],
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(dataset.widget_id)
    return is_dashboard_owner_or_member(widget.dashboard_id, user, widget_service)


def is_widget_dataset_owner(
    dataset: Union[DatasetRequestDto],
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    if (
        widget_service.widget_repository.read_by_id(dataset.widget_id).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget does not belong to user")


def is_widget_owner(
    pk: int,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    if widget_service.widget_repository.read_by_id(pk).created_by != user.id:
        raise PermissionDenied(detail="Widget does not belong to user")


def is_integration_credentials_owner(
    pk: int,
    user: User = Depends(is_authenticated),
    integration_credentials_service: IntegrationCredentialsService = Depends(
        get_integration_credentials_service
    ),
):
    if (
        integration_credentials_service.integration_credentials_repository.read_by_id(
            pk
        ).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Integration Credentials do not belong to user")


def is_leaderboard_widget_participant(
    pk: int,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(pk)
    if not widget.created_by == user.id and user.id not in widget.settings.participants:
        raise PermissionDenied
    return True


def is_dataset_owner(
    pk: int,
    user: User = Depends(is_authenticated),
    dataset_service: DatasetService = Depends(get_dataset_service),
):
    dataset = dataset_service.dataset_repository.read_by_id(pk)
    if dataset.created_by != user.id:
        raise PermissionDenied
    return True


def is_dashboard_dataset_owner_or_member(
    pk: int,
    user: User = Depends(is_authenticated),
    dataset_service: DatasetService = Depends(get_dataset_service),
):
    dataset = dataset_service.dataset_repository.read_by_id(pk, eager=True)
    if dataset.widget:
        return is_dashboard_owner_or_member(
            dataset.widget.dashboard_id, user, dataset_service
        )
    # case when the dataset belongs to template
    return is_dataset_owner(pk, user, dataset_service)


def is_dashboard_formula_owner_or_member(
    pk: int,
    user: User = Depends(is_authenticated),
    formula_service: FormulaService = Depends(get_formula_service),
):
    formula = formula_service.formula_repository.read_by_id(pk, eager=True)
    if formula.widget:
        return is_dashboard_owner_or_member(
            formula.widget.dashboard_id, user, formula_service
        )
    # case when the formula belongs to template
    return is_formula_owner(pk, user, formula_service)


def is_dashboard_parameter_owner_or_member(
    pk: int,
    user: User = Depends(is_authenticated),
    parameter_service: ParameterService = Depends(get_parameter_service),
):
    parameter = parameter_service.parameter_repository.read_by_id(pk, eager=True)
    if parameter.widget:
        return is_dashboard_owner_or_member(
            parameter.widget.dashboard_id, user, parameter_service
        )
    # case when the parameter belongs to template
    return is_parameter_owner(pk, user, parameter_service)


def is_dashboard_widget_owner_or_member(
    pk: int,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(pk)
    return is_dashboard_owner_or_member(widget.dashboard_id, user, widget_service)


def is_widget_template_dataset_owner_or_dataset_dashboard_owner_or_member_and_editor(
    pk: int,
    user: User = Depends(is_authenticated),
    dataset_service: DatasetService = Depends(get_dataset_service),
):
    """Check if the dataset belongs to template and user is owner OR dataset belongs to actual widget and user is owner or member + editor"""
    dataset = dataset_service.dataset_repository.read_by_id(pk, eager=True)
    if dataset.widget:
        is_dashboard_owner_or_member(dataset.widget.dashboard_id, user, dataset_service)
        return is_edit_session_dataset_editor(pk, user, dataset_service)
    return is_dataset_owner(pk, user, dataset_service)


def is_widget_template_parameter_owner_or_parameter_dashboard_owner_or_member_and_editor(
    pk: int,
    user: User = Depends(is_authenticated),
    parameter_service: ParameterService = Depends(get_parameter_service),
):
    """Check if the parameter belongs to template and user is owner OR parameter belongs to actual widget and user is owner or member + editor"""
    parameter = parameter_service.parameter_repository.read_by_id(pk, eager=True)
    if parameter.widget:
        is_dashboard_owner_or_member(
            parameter.widget.dashboard_id, user, parameter_service
        )
        return is_edit_session_parameter_editor(pk, user, parameter_service)
    return is_parameter_owner(pk, user, parameter_service)


def is_widget_template_formula_owner_or_formula_dashboard_owner_or_member_and_editor(
    pk: int,
    user: User = Depends(is_authenticated),
    formula_service: FormulaService = Depends(get_formula_service),
):
    """Check if the formula belongs to template and user is owner OR formula belongs to actual widget and user is owner or member + editor"""
    formula = formula_service.formula_repository.read_by_id(pk, eager=True)
    if formula.widget:
        is_dashboard_owner_or_member(formula.widget.dashboard_id, user, formula_service)
        return is_edit_session_formula_editor(pk, user, formula_service)
    return is_parameter_owner(pk, user, formula)


def is_widget_template_owner_or_widget_dashboard_owner_or_member_and_editor(
    pk: int,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    """Check if the widget belongs to template and user is owner OR widget belongs to actual widget and user is owner or member + editor"""
    widget = widget_service.widget_repository.read_by_id(pk)
    if widget.dashboard_id:
        is_dashboard_owner_or_member(widget.dashboard_id, user, widget_service)
        return is_edit_session_widget_editor(pk, user, widget_service)
    return is_widget_owner(pk, user, widget_service)


def is_widget_related_formula_owner_or_member(
    filter_query: Union[FilterFormulaDto] = Depends(),
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(filter_query.widget_id)
    return is_dashboard_owner_or_member(widget.dashboard_id, user, widget_service)


def is_widget_related_dataset_owner_or_member(
    filter_query: Union[FilterDatasetDto] = Depends(),
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(filter_query.widget_id)
    return is_dashboard_owner_or_member(widget.dashboard_id, user, widget_service)


def is_widget_related_parameter_owner_or_member(
    filter_query: Union[FilterParameterDto] = Depends(),
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(filter_query.widget_id)
    return is_dashboard_owner_or_member(widget.dashboard_id, user, widget_service)


def is_bonus_trigger_owner(
    pk: int,
    user: User = Depends(is_authenticated),
    bonus_trigger_service: BonusTriggerService = Depends(get_bonus_trigger_service),
):
    if (
        bonus_trigger_service.bonus_trigger_repository.read_by_id(pk).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Bonus trigger does not belong to user")


def is_bonus_triggers_owner(
    filter_query: FilterBonusTriggerDto = Depends(),
    user: User = Depends(is_authenticated),
    bonus_trigger_service: BonusTriggerService = Depends(get_bonus_trigger_service),
):
    if (
        bonus_trigger_service.widget_repository.read_by_id(
            filter_query.widget_id
        ).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget does not belong to user")


def is_widget_bonus_trigger_owner(
    bonus_trigger: Union[BonusTriggerRequestDto],
    user: User = Depends(is_authenticated),
    bonus_trigger_service: BonusTriggerService = Depends(get_bonus_trigger_service),
):
    if (
        bonus_trigger_service.widget_repository.read_by_id(
            bonus_trigger.widget_id
        ).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget does not belong to user")


def is_parameters_owner(
    filter_query: FilterParameterDto = Depends(),
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    if (
        widget_service.widget_repository.read_by_id(filter_query.widget_id).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget does not belong to user")


def is_parameter_owner(
    pk: int,
    user: User = Depends(is_authenticated),
    service: ParameterService = Depends(get_parameter_service),
):
    if service.parameter_repository.read_by_id(pk).created_by != user.id:
        raise PermissionDenied(detail="Parameter does not belong to user")


def is_widget_parameter_owner(
    parameter: ParameterRequestDto,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    if (
        widget_service.widget_repository.read_by_id(parameter.widget_id).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget does not belong to user")


def is_widget_parameter_owner_or_dashboard_member(
    parameter: ParameterRequestDto,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    widget = widget_service.widget_repository.read_by_id(parameter.widget_id)
    return is_dashboard_owner_or_member(widget.dashboard_id, user, widget_service)


def is_formula_set_owner(
    filter_query: FilterFormulaDto = Depends(),
    user: User = Depends(is_authenticated),
    service: FormulaService = Depends(get_widget_service),
):
    if (
        service.widget_repository.read_by_id(filter_query.widget_id).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget does not belong to user")


def is_formula_owner(
    pk: int,
    user: User = Depends(is_authenticated),
    service: FormulaService = Depends(get_formula_service),
):
    if service.formula_repository.read_by_id(pk).created_by != user.id:
        raise PermissionDenied(detail="Formula does not belong to user")


def is_widget_formula_owner(
    formula: Union[FormulaRequestDto, SetFormulaRequestDto],
    user: User = Depends(is_authenticated),
    service: FormulaService = Depends(get_widget_service),
):
    if service.widget_repository.read_by_id(formula.widget_id).created_by != user.id:
        raise PermissionDenied(detail="Widget does not belong to user")


def is_widget_template_owner(
    pk: int,
    user: User = Depends(is_authenticated),
    widget_template_service: WidgetTemplateService = Depends(
        get_widget_template_service
    ),
):
    if (
        widget_template_service.widget_template_repository.read_by_id(pk).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget template does not belong to user")


def is_related_widget_template_owner(
    filter_query: FilterDatasetForWidgetTemplate = Depends(),
    user: User = Depends(is_authenticated),
    widget_template_service: WidgetTemplateService = Depends(
        get_widget_template_service
    ),
):
    if (
        widget_template_service.get_by_id(filter_query.widget_template_id).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget template does not belong to user")


def is_widget_template_and_related_owner(
    schema: DatesetForWidgetTemplateRequestDto,
    user: User = Depends(is_authenticated),
    widget_template_service: WidgetTemplateService = Depends(
        get_widget_template_service
    ),
):
    if (
        widget_template_service.get_by_id(schema.widget_template_id).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget template does not belong to user")


def is_parameters_widget_template_owner(
    filter_query: FilterParameterForWidgetTemplateDto = Depends(),
    user: User = Depends(is_authenticated),
    widget_template_service: WidgetTemplateService = Depends(
        get_widget_template_service
    ),
):
    if (
        widget_template_service.get_by_id(filter_query.widget_template_id).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget template does not belong to user")


def is_widget_template_and_parameter_owner(
    parameter: ParameterForWidgetTemplateRequestDto,
    user: User = Depends(is_authenticated),
    widget_template_service: WidgetTemplateService = Depends(
        get_widget_template_service
    ),
):
    if (
        widget_template_service.get_by_id(parameter.widget_template_id).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget template does not belong to user")


def is_formula_widget_template_owner(
    filter_query: FilterFormulaForWidgetTemplateDto = Depends(),
    user: User = Depends(is_authenticated),
    widget_template_service: WidgetTemplateService = Depends(
        get_widget_template_service
    ),
):
    if (
        widget_template_service.get_by_id(filter_query.widget_template_id).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget template does not belong to user")


def is_widget_template_and_formula_owner(
    formula: Union[FormulaForWidgetTemplateRequestDto, SetFormulaForWidgetTemplate],
    user: User = Depends(is_authenticated),
    widget_template_service: WidgetTemplateService = Depends(
        get_widget_template_service
    ),
):
    if (
        widget_template_service.get_by_id(formula.widget_template_id).created_by
        != user.id
    ):
        raise PermissionDenied(detail="Widget template does not belong to user")


def is_dashboard_template_owner(
    pk: int,
    service: DashboardTemplateService = Depends(get_dashboard_template_service),
    user: User = Depends(is_authenticated),
):
    """Is current user owner of given dashboard template"""
    if service.get_by_id(pk).created_by != user.id:
        raise PermissionDenied(detail="Dashboard template does not belong to user")
    return True


def is_dashboard_widget_template_owner(
    widget_template: WidgetTemplateRequestDto,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    user: User = Depends(is_authenticated),
):
    dashboard_template = service.dashboard_template_repository.read_by_id(
        widget_template.dashboard_template_id  # type: ignore
    )
    if dashboard_template.created_by != user.id:
        raise PermissionDenied(detail="Dashboard template does not belong to user")
    return True


def can_use_widget_template(
    pk: int,
    user: User = Depends(is_authenticated),
    widget_template_service: WidgetTemplateService = Depends(
        get_widget_template_service
    ),
):
    if widget_template_service.can_use_widget_template(pk, user):
        raise PermissionDenied(
            detail="You don't have permission to perform this action."
        )
    return True


def is_admin(user: User = Depends(is_authenticated)):
    if user.role == "Admin":
        return True
    raise PermissionDenied


def can_view_dashboard(
    pk: int,
    user: User = Depends(is_authenticated),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
    is_owner_or_shared: bool = Depends(is_dashboard_owner_or_shared),
):
    dashboard = dashboard_service.dashboard_repository.read_by_id(pk)
    if dashboard.dashboard_template:
        dashboard_template_uid = dashboard.dashboard_template.uid.value
        if not has_dashboard_permissions(user.role_permissions, dashboard_template_uid):
            raise PermissionDenied
    return True


def can_view_widget(
    pk: int,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    dashboard = widget_service.widget_repository.read_by_id(pk).dashboard
    if dashboard.dashboard_template:
        dashboard_template_uid = dashboard.dashboard_template.uid.value
        if not has_dashboard_permissions(user.role_permissions, dashboard_template_uid):
            raise PermissionDenied
    return True


def can_create_widget(
    widget: WidgetRequestDto,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    """Check if user has permissions to create widgets for dashboard"""
    dashboard = widget_service.dashboard_repository.read_by_id(widget.dashboard_id)
    if dashboard.dashboard_template and dashboard.dashboard_template.uid:
        dashboard_template_uid = dashboard.dashboard_template.uid.value
        if not has_dashboard_permissions(user.role_permissions, dashboard_template_uid):
            raise PermissionDenied(
                detail="You don't have permissions to create widget for this dashboard"
            )
    return True


def is_widget_dashboard_owner_or_shared(
    widget: WidgetRequestDto,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
    dashboard_service: DashboardService = Depends(get_dashboard_service),
    can_create_dashboard_widget: bool = Depends(can_create_widget),
):
    """Is given widget's dashboard belongs to or shared to given user"""
    dashboard = widget_service.dashboard_repository.read_by_id(widget.dashboard_id)
    if dashboard_service.dashboard_user_repository.filter_by_dict(
        {"dashboard_id": dashboard.id, "user_id": user.id}
    ).all():
        return True
    raise PermissionDenied(detail="You can't create widget for this dashboard.")


def is_widget_dashboard_owner_or_member(
    widget: WidgetRequestDto,
    user: User = Depends(is_authenticated),
    widget_service: WidgetService = Depends(get_widget_service),
):
    return is_dashboard_owner_or_member(widget.dashboard_id, user, widget_service)


def has_admin_role(user: User = Depends(is_authenticated)):
    if user.role != "Admin":
        raise PermissionDenied(detail="User doesn't have Admin role")
    return user


def can_view_widgets(
    filter_query: FilterWidgetDto = Depends(),
    user: User = Depends(is_authenticated),
    service: WidgetService = Depends(get_widget_service),
):
    dashboard = service.dashboard_repository.read_by_id(
        filter_query.dashboard_id, user_id=user.id
    )
    if dashboard and dashboard.dashboard_template:
        dashboard_template_uid = dashboard.dashboard_template.uid.value
        if not has_dashboard_permissions(user.role_permissions, dashboard_template_uid):
            raise PermissionDenied
    return True
