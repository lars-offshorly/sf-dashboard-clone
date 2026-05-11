import logging
from typing import Tuple, List, Dict

from core.common.enum import WidgetFormulaTypes
from core.dto.request.dataset import DatesetForWidgetTemplateDto
from core.dto.request.formula import FormulaForWidgetTemplateDto
from core.dto.request.parameter import ParameterForWidgetTemplateDto
from core.models import WidgetTemplate

logger = logging.getLogger(__name__)


def copy_widget_template_to_widget(
    service,
    widget_template_or_id: WidgetTemplate | int,
    widget_id: int,
    user_id: int,
    is_for_dashboard_template_copy: bool = False,
) -> Tuple[
    List[ParameterForWidgetTemplateDto],
    List[DatesetForWidgetTemplateDto],
    List[FormulaForWidgetTemplateDto],
]:
    if isinstance(widget_template_or_id, int):
        widget_template = service.widget_template_repository.read_by_id(
            widget_template_or_id, eager=True
        )
    else:
        widget_template = widget_template_or_id

    # add parameters
    parameters_schema = []
    for parameter in widget_template.parameters:
        parameter_schema = ParameterForWidgetTemplateDto.from_orm(parameter)
        parameter_schema.widget_template_id = None
        parameter_schema.widget_id = widget_id
        parameter_schema.created_by = user_id
        parameter_schema.updated_by = None
        parameters_schema.append(parameter_schema)
    if not is_for_dashboard_template_copy:
        service.parameter_repository.bulk_create(parameters_schema)

    datasets_schema = []
    for dataset in widget_template.datasets:
        dataset_schema = DatesetForWidgetTemplateDto.from_orm(dataset)
        dataset_schema.widget_id = widget_id
        dataset_schema.widget_template_id = None
        dataset_schema.created_by = user_id
        dataset_schema.updated_by = None
        datasets_schema.append(dataset_schema)
    new_datasets = service.dataset_repository.bulk_create_returning(
        [s.dict() for s in datasets_schema]
    )
    dataset_to_new_dataset_id: Dict[int, int] = dict(
        zip(
            [old_dataset.id for old_dataset in widget_template.datasets],
            [new_dataset.id for new_dataset in new_datasets],
        )
    )

    formulas_schema = []
    for formula_item in [
        x
        for x in widget_template.formula
        if x.value in {str(d.id) for d in widget_template.datasets}
        and x.type_ == WidgetFormulaTypes.DATASET
    ]:
        formula_schema = FormulaForWidgetTemplateDto.from_orm(formula_item)
        formula_schema.widget_id = widget_id
        formula_schema.widget_template_id = None
        formula_schema.value = str(dataset_to_new_dataset_id[int(formula_item.value)])
        formula_schema.created_by = user_id
        formula_schema.updated_by = None
        formulas_schema.append(formula_schema)

    # add operator or number type formula items
    for formula_item in [
        x
        for x in widget_template.formula
        if x.type_ in {WidgetFormulaTypes.NUMBER, WidgetFormulaTypes.OPERATOR}
    ]:
        formula_schema = FormulaForWidgetTemplateDto.from_orm(formula_item)
        formula_schema.widget_id = widget_id
        formula_schema.widget_template_id = None
        formula_schema.created_by = user_id
        formula_schema.updated_by = None
        formulas_schema.append(formula_schema)

    if not is_for_dashboard_template_copy:
        service.formula_repository.bulk_create(formulas_schema)

    logger.info(
        "Detected %d parameters, %d datasets, %d formulas for widget template %d copy",
        len(parameters_schema),
        len(datasets_schema),
        len(formulas_schema),
        widget_template.id,
    )
    return parameters_schema, datasets_schema, formulas_schema
