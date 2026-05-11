from core.common.enum import WidgetFormulaTypes
from core.dto.request.dataset import DatesetForWidgetTemplateDto
from core.dto.request.formula import FormulaForWidgetTemplateDto
from core.dto.request.parameter import ParameterForWidgetTemplateDto
from core.dto.request.widget_settings import SettingsForWidgetTemplateDto
from core.dto.request.widget_template import SharedWidgetTemplateDto
from core.models import Formula
from core.services.widget_template import WidgetTemplateService
from core.util.sns_messages import get_widget_template_shared_sns_message
from core.util.utils import publish_to_sns_topic


def widget_template_sharing(
    widget_template_service: WidgetTemplateService,
    widget_template_id: int,
    shared_to: list[int],
):
    custom_category = widget_template_service.get_category("Custom")

    widget_template = widget_template_service.get_by_id(widget_template_id)
    datasets = widget_template_service.dataset_repository.filter_by_dict(
        {"widget_template_id": widget_template_id}
    )

    parameters = widget_template_service.parameter_repository.filter_by_dict(
        {"widget_template_id": widget_template_id}
    )

    # add operator or number type formula items
    formulas = widget_template_service.formula_repository.filter_by_dict(
        {"widget_template_id": widget_template_id}
    ).filter(
        Formula.type_.in_([WidgetFormulaTypes.NUMBER, WidgetFormulaTypes.OPERATOR])
    )

    parameters_schema = []
    formulas_schema = []

    for user_id in shared_to:
        new_widget_template_schema = SharedWidgetTemplateDto.from_orm(widget_template)
        new_widget_template_schema.created_by = user_id
        new_widget_template_schema.updated_by = None
        new_widget_template_schema.shared_by = widget_template.created_by
        new_widget_template_schema.parent_id = widget_template.id
        new_widget_template_schema.settings = SettingsForWidgetTemplateDto().from_orm(  # type: ignore
            widget_template.settings
        )
        new_widget_template_schema.settings.created_by = user_id
        new_widget_template_schema.widget_category_id = custom_category.id
        new_widget_template = widget_template_service.add_with_settings(
            new_widget_template_schema
        )

        for parameter in parameters.all():
            parameter_schema = ParameterForWidgetTemplateDto.from_orm(parameter)
            parameter_schema.widget_template_id = new_widget_template.id
            parameter_schema.widget_id = None
            parameter_schema.created_by = user_id
            parameter_schema.updated_by = None
            parameters_schema.append(parameter_schema)

        # add operator or number type formula items
        for formula_item in formulas.all():
            formula_schema = FormulaForWidgetTemplateDto.from_orm(formula_item)
            formula_schema.widget_template_id = new_widget_template.id
            formula_schema.widget_id = None
            formula_schema.created_by = user_id
            formula_schema.updated_by = None
            formulas_schema.append(formula_schema)

        for dataset in datasets.all():
            dataset_schema = DatesetForWidgetTemplateDto.from_orm(dataset)
            dataset_schema.widget_template_id = new_widget_template.id
            dataset_schema.widget_id = None
            dataset_schema.created_by = user_id
            dataset_schema.updated_by = None
            new_dataset = widget_template_service.dataset_repository.create(
                dataset_schema
            )

            formulas = widget_template_service.formula_repository.filter_by_dict(
                {
                    "widget_template_id": widget_template_id,
                    "type_": WidgetFormulaTypes.DATASET,
                    "value": str(dataset.id),
                }
            )
            for formula_item in formulas.all():
                formula_schema = FormulaForWidgetTemplateDto.from_orm(formula_item)
                formula_schema.widget_template_id = new_widget_template.id
                formula_schema.widget_id = None
                formula_schema.value = str(new_dataset.id)
                formula_schema.created_by = user_id
                formula_schema.updated_by = None
                formulas_schema.append(formula_schema)

    widget_template_service.parameter_repository.bulk_create(parameters_schema)
    widget_template_service.formula_repository.bulk_create(formulas_schema)

    message = get_widget_template_shared_sns_message(widget_template_id, shared_to)
    publish_to_sns_topic([message])
