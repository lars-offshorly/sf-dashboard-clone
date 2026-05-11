from sqlalchemy.orm import Query

from core.common.enum import WidgetFormulaTypes
from core.dto.request.dataset import DatasetRequestDto, DatesetForWidgetTemplateDto
from core.dto.request.formula import FormulaForWidgetTemplateDto
from core.dto.request.parameter import ParameterForWidgetTemplateDto
from core.models import Formula
from core.services.widget_template import WidgetTemplateService


def copy_widget_to_widget_template(
    widget_template_service: WidgetTemplateService,
    widget_id: int,
    widget_template_id: int,
    user_id: int,
):
    # add parameters
    parameters = widget_template_service.parameter_repository.filter_by_dict(
        {"widget_id": widget_id}
    )
    parameters_schema = []
    formulas_schema = []

    for parameter in parameters:
        parameter_schema = ParameterForWidgetTemplateDto.from_orm(parameter)
        parameter_schema.widget_template_id = widget_template_id
        parameter_schema.widget_id = None
        parameters_schema.append(parameter_schema)
    widget_template_service.parameter_repository.bulk_create(parameters_schema)

    # add datasets and formula items. O(datasets.count + formula_items.count)
    datasets = widget_template_service.dataset_repository.filter_by_dict(
        {"widget_id": widget_id}
    )
    for dataset in datasets.all():
        dataset_schema = DatesetForWidgetTemplateDto.from_orm(dataset)
        dataset_schema.widget_template_id = widget_template_id
        dataset_schema.widget_id = None
        dataset_schema.created_by = user_id
        dataset_schema.updated_by = None
        new_dataset = widget_template_service.dataset_repository.create(dataset_schema)

        formulas = widget_template_service.formula_repository.filter_by_dict(
            {
                "widget_id": widget_id,
                "type_": WidgetFormulaTypes.DATASET,
                "value": str(dataset.id),
            }
        )
        for formula_item in formulas.all():
            formula_schema = FormulaForWidgetTemplateDto.from_orm(formula_item)
            formula_schema.widget_template_id = widget_template_id
            formula_schema.widget_id = None
            formula_schema.value = str(new_dataset.id)
            formula_schema.created_by = user_id
            formula_schema.updated_by = None
            formulas_schema.append(formula_schema)

    # add operator or number type formula items
    formulas = widget_template_service.formula_repository.filter_by_dict(
        {
            "widget_id": widget_id,
        }
    ).filter(
        Formula.type_.in_([WidgetFormulaTypes.NUMBER, WidgetFormulaTypes.OPERATOR])
    )
    for formula_item in formulas.all():
        formula_schema = FormulaForWidgetTemplateDto.from_orm(formula_item)
        formula_schema.widget_template_id = widget_template_id
        formula_schema.widget_id = None
        formula_schema.created_by = user_id
        formula_schema.updated_by = None
        formulas_schema.append(formula_schema)
    widget_template_service.formula_repository.bulk_create(formulas_schema)
