from sqladmin import Admin, ModelView

from core.models import (
    AutoAccept,
    Category,
    Dashboard,
    DashboardTemplate,
    DashboardUser,
    Dataset,
    DataSource,
    FilterField,
    Folder,
    Formula,
    Parameter,
    UserSettings,
    Widget,
    WidgetCategory,
    WidgetSettings,
    WidgetTemplate,
    WidgetType,
)
from core.util.helpers import get_model_columns


class AutoAcceptAdmin(ModelView, model=AutoAccept):
    column_list = get_model_columns(AutoAccept)


class CategoryAdmin(ModelView, model=Category):
    column_list = get_model_columns(Category)
    form_excluded_columns = [Category.dashboard_templates]


class DashboardUserAdmin(ModelView, model=DashboardUser):
    column_list = get_model_columns(DashboardUser)


class DashboardAdmin(ModelView, model=Dashboard):
    column_list = get_model_columns(Dashboard)
    form_ajax_refs = {
        "dashboard_users": {
            "fields": ("id",),
            "order_by": "id",
        },
        "widgets": {
            "fields": ("id",),
            "order_by": "id",
        },
    }


class DashboardTemplateAdmin(ModelView, model=DashboardTemplate):
    column_list = get_model_columns(DashboardTemplate)
    form_ajax_refs = {
        "widget_templates": {
            "fields": ("id",),
            "order_by": "id",
        }
    }


class DatesetAdmin(ModelView, model=Dataset):
    column_list = get_model_columns(Dataset)


class FolderAdmin(ModelView, model=Folder):
    column_list = get_model_columns(Folder)
    form_ajax_refs = {
        "dashboard_users": {
            "fields": ("id",),
            "order_by": "id",
        }
    }


class WidgetAdmin(ModelView, model=Widget):
    column_list = get_model_columns(Widget)
    form_ajax_refs = {
        "datasets": {
            "fields": ("id",),
            "order_by": "id",
        },
        "parameters": {
            "fields": ("id",),
            "order_by": "id",
        },
        "formula": {
            "fields": ("id",),
            "order_by": "id",
        },
    }


class WidgetSettingsAdmin(ModelView, model=WidgetSettings):
    column_list = get_model_columns(WidgetSettings)


class WidgetTypeAdmin(ModelView, model=WidgetType):
    column_list = get_model_columns(WidgetType)
    form_excluded_columns = [WidgetType.widgets, WidgetType.widget_templates]


class DataSourceAdmin(ModelView, model=DataSource):
    column_list = get_model_columns(DataSource)


class FilterFieldAdmin(ModelView, model=FilterField):
    column_list = get_model_columns(FilterField)


class FormulaAdmin(ModelView, model=Formula):
    column_list = get_model_columns(Formula)


class ParameterAdmin(ModelView, model=Parameter):
    column_list = get_model_columns(Parameter)


class UserSettingsAdmin(ModelView, model=UserSettings):
    column_list = get_model_columns(UserSettings)


class WidgetCategoryAdmin(ModelView, model=WidgetCategory):
    column_list = get_model_columns(WidgetCategory)
    form_excluded_columns = [WidgetCategory.widget_templates]


class WidgetTemplateAdmin(ModelView, model=WidgetTemplate):
    column_list = get_model_columns(WidgetTemplate)
    column_details_exclude_list = ["children"]
    form_excluded_columns = ["children"]
    form_ajax_refs = {
        "datasets": {
            "fields": ("id",),
            "order_by": "id",
        },
        "parameters": {
            "fields": ("id",),
            "order_by": "id",
        },
        "formula": {
            "fields": ("id",),
            "order_by": "id",
        },
    }


def add_views(admin: Admin):
    admin.add_view(AutoAcceptAdmin)
    admin.add_view(CategoryAdmin)
    admin.add_view(DashboardAdmin)
    admin.add_view(DashboardUserAdmin)
    admin.add_view(DashboardTemplateAdmin)
    admin.add_view(DatesetAdmin)
    admin.add_view(FolderAdmin)
    admin.add_view(WidgetAdmin)
    admin.add_view(WidgetSettingsAdmin)
    admin.add_view(WidgetTypeAdmin)
    admin.add_view(DataSourceAdmin)
    admin.add_view(FilterFieldAdmin)
    admin.add_view(FormulaAdmin)
    admin.add_view(ParameterAdmin)
    admin.add_view(UserSettingsAdmin)
    admin.add_view(WidgetCategoryAdmin)
    admin.add_view(WidgetTemplateAdmin)
