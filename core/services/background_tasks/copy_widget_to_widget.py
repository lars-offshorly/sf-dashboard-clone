from core.common.enum import WidgetFormulaTypes
from core.dto.request.dataset import DatasetRequestDto
from core.dto.request.formula import FormulaRequestDto
from core.dto.request.parameter import ParameterRequestDto
from core.models import Formula


def copy_widget_to_widget(
    service, old_widget_id: int, new_widget_id: int, user_id: int
):
    # add parameters
    parameters = service.parameter_repository.filter_by_dict(
        {"widget_id": old_widget_id}
    )
    parameters_schema = []
    for parameter in parameters.all():
        parameter_schema = ParameterRequestDto.from_orm(parameter)
        parameter_schema.widget_id = new_widget_id
        parameter_schema.created_by = user_id
        parameter_schema.updated_by = None
        parameters_schema.append(parameter_schema)
    service.parameter_repository.bulk_create(parameters_schema)

    # add datasets and formula items. O(datasets.count + formula_items.count)
    datasets = service.dataset_repository.filter_by_dict({"widget_id": old_widget_id})
    formulas_schema = []
    for dataset in datasets.all():
        dataset_schema = DatasetRequestDto.from_orm(dataset)
        dataset_schema.widget_id = new_widget_id
        dataset_schema.created_by = user_id
        dataset_schema.updated_by = None
        new_dataset = service.dataset_repository.create(dataset_schema)

        formulas = service.formula_repository.filter_by_dict(
            {
                "widget_id": old_widget_id,
                "type_": WidgetFormulaTypes.DATASET,
                "value": str(dataset.id),
            }
        )
        for formula_item in formulas.all():
            formula_schema = FormulaRequestDto.from_orm(formula_item)
            formula_schema.widget_id = new_widget_id
            formula_schema.value = str(new_dataset.id)
            formula_schema.created_by = user_id
            formula_schema.updated_by = None
            formulas_schema.append(formula_schema)

    # add operator or number type formula items
    formulas = service.formula_repository.filter_by_dict(
        {"widget_id": old_widget_id}
    ).filter(
        Formula.type_.in_([WidgetFormulaTypes.NUMBER, WidgetFormulaTypes.OPERATOR])
    )
    for formula_item in formulas.all():
        formula_schema = FormulaRequestDto.from_orm(formula_item)
        formula_schema.widget_id = new_widget_id
        formula_schema.created_by = user_id
        formula_schema.updated_by = None
        formulas_schema.append(formula_schema)

    service.formula_repository.bulk_create(formulas_schema)
