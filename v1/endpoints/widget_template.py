from typing import Dict, List

from fastapi import APIRouter, BackgroundTasks, Depends

from core.dto.base.dto import BulkDeleteDto
from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.widget_settings import UpdateWidgetSettingsDto
from core.dto.request.widget_template import (
    FilterSuggestedWidgetTemplateDto,
    FilterWidgetTemplateDto,
    ShareWidgetTemplateDto,
    UpdateWidgetTemplateDto,
    UseWidgetTemplateDto,
    WidgetTemplateRequestDto,
    BulkUpdateWidgetTemplateDto,
)
from core.dto.response.widget import WidgetResponseDto
from core.dto.response.widget_template import WidgetTemplateResponseDto
from core.security.auth import is_authenticated
from core.security.permissions import (
    is_widget_template_owner,
    can_use_widget_template,
    has_permission,
)
from core.util.permissions import get_user_permissions
from core.services.background_tasks.copy_widget_template_to_widget import (
    copy_widget_template_to_widget,
)
from core.services.background_tasks.share_widget_template import widget_template_sharing
from core.services.widget_template import (
    WidgetTemplateService,
    get_widget_template_service,
)

router = APIRouter(tags=["widget_template"])


@router.get("/widget-templates/")
def get_widget_templates(
    filter_query: FilterWidgetTemplateDto = Depends(),
    service: WidgetTemplateService = Depends(get_widget_template_service),
    user: User = Depends(is_authenticated),
) -> PaginatedResponse[WidgetTemplateResponseDto]:  # type: ignore
    filter_query.created_by = None
    filter_query.updated_by = None
    filter_query.scope__overlaps = get_user_permissions(user)
    return service.get_widget_templates(filter_query, user_id=user.id)


@router.post("/widget-templates/")
def create_widget_template(
    widget_template: WidgetTemplateRequestDto,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    user: User = Depends(is_authenticated),
    # is_dashboard_template_owner: bool = Depends(is_dashboard_widget_template_owner),
) -> WidgetTemplateResponseDto:
    widget_template.created_by = user.id
    return service.add_with_settings(widget_template)


@router.delete("/widget-templates/bulk-delete/")
def bulk_delete_widget_templates(
    widget_templates: BulkDeleteDto,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    can_edit_organization: bool = Depends(has_permission("Edit", "Organization")),
) -> dict[str, str]:
    service.bulk_delete(widget_templates.ids)
    return {"message": "Successfully deleted!"}


@router.patch("/widget-templates/")
def bulk_update_widget_templates(
    widget_templates: list[BulkUpdateWidgetTemplateDto],
    service: WidgetTemplateService = Depends(get_widget_template_service),
    user: User = Depends(is_authenticated),
    can_edit_organization: bool = Depends(has_permission("Edit", "Organization")),
) -> dict[str, str]:
    for widget_template in widget_templates:
        widget_template.updated_by = user.id
    service.bulk_update(widget_templates)
    return {"message": "Successfully updated!"}


@router.get("/widget-templates/{pk}/")
def get_widget_template(
    pk: int, service: WidgetTemplateService = Depends(get_widget_template_service)
) -> WidgetTemplateResponseDto:
    return service.get_by_id(pk)


@router.patch("/widget-templates/{pk}/")
def update_widget_template(
    pk: int,
    widget_template: UpdateWidgetTemplateDto,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    user: User = Depends(is_authenticated),
    is_owner=Depends(is_widget_template_owner),
) -> WidgetTemplateResponseDto:
    widget_template.updated_by = user.id
    return service.patch(pk, widget_template)


@router.delete("/widget-templates/{pk}/")
def delete_widget_template(
    pk: int,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    is_owner=Depends(is_widget_template_owner),
) -> Dict[str, str]:
    service.remove_by_id(pk)
    return {"message": "Successfully deleted!"}


@router.patch("/widget-templates/{pk}/settings/")
def change_settings(
    pk: int,
    schema: UpdateWidgetSettingsDto,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    is_owner=Depends(is_widget_template_owner),
) -> WidgetTemplateResponseDto:
    return service.change_settings(pk, schema)


@router.post("/widget-templates/{pk}/share/")
def share_widget_template(
    pk: int,
    schema: ShareWidgetTemplateDto,
    background_tasks: BackgroundTasks,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    is_owner=Depends(is_widget_template_owner),
) -> Dict[str, str]:
    service.share(pk, schema)
    background_tasks.add_task(widget_template_sharing, service, pk, schema.shared_to)
    return {"message": "Successfully shared!"}


@router.post("/widget-templates/{pk}/use/")
def use(
    pk: int,
    schema: UseWidgetTemplateDto,
    background_tasks: BackgroundTasks,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    user: User = Depends(is_authenticated),
    can_use=Depends(can_use_widget_template),
) -> WidgetResponseDto:
    schema.updated_by = user.id
    widget = service.use(pk, schema, user.id)
    background_tasks.add_task(
        copy_widget_template_to_widget, service, pk, widget.id, user.id
    )
    return widget


@router.get("/widget-templates/{pk}/shared-users")
def get_shared_users(
    pk: int,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    is_owner=Depends(is_widget_template_owner),
) -> List:
    return service.get_shared_users(pk)


@router.delete("/widget-templates/{pk}/remove-shared-users")
def remove_shared_users(
    pk: int,
    schema: BulkDeleteDto,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    is_owner=Depends(is_widget_template_owner),
) -> Dict[str, str]:
    service.remove_shared_users(pk, schema)
    return {"message": "Successfully removed!"}


@router.patch("/widget-templates/{pk}/stop-sharing")
def stop_sharing(
    pk: int,
    service: WidgetTemplateService = Depends(get_widget_template_service),
    is_owner=Depends(is_widget_template_owner),
) -> Dict[str, str]:
    service.stop_sharing(pk)
    return {"message": "Sharing successfully stopped"}


@router.get("/suggested-widgets/")
def get_suggested_widgets(
    filter_query: FilterSuggestedWidgetTemplateDto = Depends(),
    service: WidgetTemplateService = Depends(get_widget_template_service),
    user: User = Depends(is_authenticated),
) -> PaginatedResponse[WidgetTemplateResponseDto]:  # type: ignore
    filter_query.scope__overlaps = get_user_permissions(user)
    return service.get_suggested_widget_templates(filter_query)
