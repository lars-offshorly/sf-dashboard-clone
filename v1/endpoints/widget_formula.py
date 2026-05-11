from typing import Dict

from fastapi import APIRouter, Depends

from core.dto.base.dto import BulkDeleteDto
from core.dto.common.pagination import PaginatedResponse
from core.dto.common.user import User
from core.dto.request.formula import (
    FilterFormulaDto,
    FilterFormulaForWidgetTemplateDto,
    FormulaForWidgetTemplateRequestDto,
    FormulaRequestDto,
    SetFormulaForWidgetTemplate,
    SetFormulaRequestDto,
    UpdateFormulaDto,
)
from core.dto.response.formula import (
    FormulaForWidgetTemplateResponseDto,
    FormulaResponseDto,
)
from core.security.auth import is_authenticated
from core.security.permissions import (
    is_formula_owner,
    is_formula_set_owner,
    is_formula_widget_template_owner,
    is_widget_formula_owner,
    is_widget_template_and_formula_owner,
    is_widget_related_formula_owner_or_member,
    is_widget_formula_owner_or_dashboard_member,
    is_edit_session_widget_formula_editor,
    is_dashboard_formula_owner_or_member,
    is_edit_session_formula_editor,
    is_widget_template_formula_owner_or_formula_dashboard_owner_or_member_and_editor,
)
from core.services.formula import FormulaService, get_formula_service

router = APIRouter(tags=["formula"])


@router.get("/formula/")
def get_formula_items(
    filter_query: FilterFormulaDto = Depends(),
    service: FormulaService = Depends(get_formula_service),
    is_owner_or_member: bool = Depends(is_widget_related_formula_owner_or_member),
) -> PaginatedResponse[FormulaResponseDto]:  # type: ignore
    formulas = service.get_list(filter_query)
    return formulas


@router.post("/formula/")
def create_formula_item(
    formula: FormulaRequestDto,
    service: FormulaService = Depends(get_formula_service),
    user: User = Depends(is_authenticated),
    is_owner_or_member=Depends(is_widget_formula_owner_or_dashboard_member),
    is_editor=Depends(is_edit_session_widget_formula_editor),
) -> FormulaResponseDto:
    formula.created_by = user.id
    return service.add(formula)


@router.post("/set-formula/")
def set_formula(
    formula: SetFormulaRequestDto,
    service: FormulaService = Depends(get_formula_service),
    user: User = Depends(is_authenticated),
    is_owner_or_member=Depends(is_widget_formula_owner_or_dashboard_member),
    is_editor=Depends(is_edit_session_widget_formula_editor),
) -> PaginatedResponse[FormulaResponseDto]:  # type: ignore
    formula.user_id = user.id
    return service.set_formula(formula)


@router.get("/formula/{pk}/")
def get_formula_item(
    pk: int,
    service: FormulaService = Depends(get_formula_service),
    is_owner_or_member: bool = Depends(is_dashboard_formula_owner_or_member),
) -> FormulaResponseDto:
    return service.get_by_id(pk)


@router.patch("/formula/{pk}/")
def update_formula_item(
    pk: int,
    formula: UpdateFormulaDto,
    service: FormulaService = Depends(get_formula_service),
    user: User = Depends(is_authenticated),
    is_owner_or_member: bool = Depends(is_dashboard_formula_owner_or_member),
    is_editor=Depends(is_edit_session_formula_editor),
) -> FormulaResponseDto:
    formula.updated_by = user.id
    return service.update_formula_item(pk, formula, user.id)


@router.delete("/formula/{pk}/")
def delete_formula_item(
    pk: int,
    service: FormulaService = Depends(get_formula_service),
    user: User = Depends(is_authenticated),
    is_owner_or_editor: bool = Depends(
        is_widget_template_formula_owner_or_formula_dashboard_owner_or_member_and_editor
    ),
) -> Dict[str, str]:
    service.delete_formula_item(pk, user.id)
    return {"message": "Successfully deleted!"}


@router.delete("/formula/")
def delete_formula(
    schema: BulkDeleteDto,
    service: FormulaService = Depends(get_formula_service),
    user: User = Depends(is_authenticated),
) -> Dict[str, str]:
    service.delete_formula(schema, user.id)
    return {"message": "Successfully deleted!"}


@router.get("/widget-template/formula/")
def get_formula_items_for_widget_template(
    filter_query: FilterFormulaForWidgetTemplateDto = Depends(),
    service: FormulaService = Depends(get_formula_service),
    is_owner: bool = Depends(is_formula_widget_template_owner),
) -> PaginatedResponse[FormulaForWidgetTemplateResponseDto]:  # type: ignore
    formulas = service.get_list(filter_query)
    return formulas


@router.post("/widget-template/formula/")
def create_formula_item_for_widget_template(
    formula: FormulaForWidgetTemplateRequestDto,
    service: FormulaService = Depends(get_formula_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_widget_template_and_formula_owner),
) -> FormulaForWidgetTemplateResponseDto:
    formula.created_by = user.id
    return service.add_for_widget_template(formula)


@router.post("/widget-template/set-formula/")
def set_formula_for_widget_template(
    formula: SetFormulaForWidgetTemplate,
    service: FormulaService = Depends(get_formula_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_widget_template_and_formula_owner),
) -> PaginatedResponse[FormulaForWidgetTemplateResponseDto]:  # type: ignore
    formula.user_id = user.id
    return service.set_formula_for_widget_template(formula)


@router.get("/widget-template/formula/{pk}/")
def get_formula_item_for_widget_template(
    pk: int,
    service: FormulaService = Depends(get_formula_service),
    is_owner: bool = Depends(is_formula_owner),
) -> FormulaForWidgetTemplateResponseDto:
    return service.get_by_id(pk)


@router.patch("/widget-template/formula/{pk}/")
def update_formula_item_for_widget_template(
    pk: int,
    formula: UpdateFormulaDto,
    service: FormulaService = Depends(get_formula_service),
    user: User = Depends(is_authenticated),
    is_owner: bool = Depends(is_formula_owner),
) -> FormulaForWidgetTemplateResponseDto:
    formula.updated_by = user.id
    return service.patch(pk, formula)
