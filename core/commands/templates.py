# pylint: disable=broad-exception-caught
import json
from typing import Optional

import typer
from sqlalchemy import and_
from sqlalchemy.orm import Session

from core.dto.request.category import CategoryRequestDto
from core.dto.request.dashboard_template import (
    DashboardTemplateRequestDto,
    DashboardTemplateForDataMigrationDto,
)
from core.dto.request.widget_settings import SettingsForDataMigrationDto
from core.dto.request.widget_template import WidgetTemplateForDataMigrationDto
from core.models import DashboardTemplate, WidgetSettings, Widget, Dashboard
from core.repository import CategoryRepository, DashboardTemplateRepository
from core.util.constants import DASHBOARD_TEMPLATES
from core.data_migrations.client import JsonLoadClient
from core.data_migrations.manager import MigrateManager
from core.models.commons.database import SessionLocal
from core.common.enum import DashboardModules
from core.conf import settings
from core.models.commons.database import get_session
from core.repository.widget_category import WidgetCategoryRepository
from core.repository.widget_type import WidgetTypeRepository

logger = settings.LOGGER

templates_app = typer.Typer()


@templates_app.command("migrate")
def migrate(update: bool = False, session=None):
    is_command = not session

    assert settings.ADMIN_USER_ID is not None, "ADMIN_USER_ID parameter is required."

    session = session or SessionLocal()
    client = JsonLoadClient("core/data_migrations/dev_dashboard_data.json")
    manager = MigrateManager(client, session, update_existing_instances=update)

    logger.info("Creating categories...")
    manager.create_categories()
    logger.info("Categories created successfully.")

    logger.info("Creating widget types...")
    manager.create_widget_types()
    logger.info("Widget types created successfully.")

    logger.info("Creating widget categories...")
    manager.create_widget_categories()
    logger.info("Widget categories created successfully.")

    logger.info("Creating dashboard and widget templates...")
    manager.create_dashboard_templates()
    logger.info("Dashboard and widget templates created successfully.")

    logger.info("Creating widget templates with UID...")
    manager.create_widget_templates_with_uid()
    logger.info("Widget templates with UID created successfully.")

    if is_command:
        session.close()

    logger.info("Data migration finished.")


@templates_app.command("create_dashboard_templates")
def create_dashboard_templates():
    session = SessionLocal()
    try:
        category_repository = CategoryRepository(session)
        template_repository = DashboardTemplateRepository(session)
        for template_data in DASHBOARD_TEMPLATES:
            category = category_repository.filter_by_dict(
                {"name": template_data.get("category_name")}
            ).first()
            if category:
                template_data["categoryId"] = category.id
            else:
                template_data["categoryId"] = category_repository.create(
                    CategoryRequestDto(name=template_data.get("category_name"))
                ).id
            template_data.pop("category_name")
            template_repository.create(DashboardTemplateRequestDto(**template_data))
    except Exception as e:
        session.rollback()
        logger.warning("Failed to create dashboard templates: %s", e)
    finally:
        session.close()


@templates_app.command("delete_redundant_widget_templates")
def delete_redundant_widget_templates():
    sess = SessionLocal()
    try:
        manager = MigrateManager(None, sess)  # type: ignore
        manager.delete_widget_templates()
    except Exception as e:
        sess.rollback()
        logger.warning("Failed to delete widget templates: %s", e)
    finally:
        sess.close()


@templates_app.command("update_widget_categories")
def update_widget_categories():
    WIDGET_CATEGORY_MODULES_MAP = {
        "Custom": [DashboardModules.dashboards],
        "Personal": [DashboardModules.dashboards],
        "Marketing": [DashboardModules.dashboards],
        "Finance": [DashboardModules.dashboards],
        "Human Resource": [DashboardModules.dashboards, DashboardModules.hr_hub],
        "Projects": [DashboardModules.dashboards, DashboardModules.projects],
        "Sales": [DashboardModules.dashboards],
        "Tickets": [DashboardModules.dashboards, DashboardModules.tickets],
        "Training": [DashboardModules.dashboards],
    }

    WIDGET_TYPE_MODULES_MAP = {
        "Attendance Widget": [
            DashboardModules.dashboards,
            DashboardModules.hr_hub,
        ],
        "news feed": [
            DashboardModules.dashboards,
        ],
        "calendar": [
            DashboardModules.dashboards,
            DashboardModules.projects,
            DashboardModules.hr_hub,
            DashboardModules.tickets,
            DashboardModules.weaves,
        ],
        "list": [
            DashboardModules.dashboards,
            DashboardModules.projects,
            DashboardModules.hr_hub,
            DashboardModules.tickets,
            DashboardModules.weaves,
        ],
        "chart": [
            DashboardModules.dashboards,
            DashboardModules.projects,
            DashboardModules.hr_hub,
            DashboardModules.tickets,
            DashboardModules.weaves,
        ],
        "text": [
            DashboardModules.dashboards,
            DashboardModules.projects,
            DashboardModules.hr_hub,
            DashboardModules.tickets,
            DashboardModules.weaves,
        ],
        "numeric": [
            DashboardModules.dashboards,
            DashboardModules.projects,
            DashboardModules.hr_hub,
            DashboardModules.tickets,
            DashboardModules.weaves,
        ],
    }
    with get_session() as session:
        widget_categories = WidgetCategoryRepository(session).filter_by_dict(
            {"name__in": WIDGET_CATEGORY_MODULES_MAP},
        )
        widget_types = WidgetTypeRepository(session).filter_by_dict(
            {"name__in": WIDGET_TYPE_MODULES_MAP},
        )
        try:
            for category in widget_categories:
                WidgetCategoryRepository(session).update_attr(
                    category.id, "modules", WIDGET_CATEGORY_MODULES_MAP[category.name]
                )
            for type_ in widget_types:
                WidgetTypeRepository(session).update_attr(
                    type_.id, "modules", WIDGET_TYPE_MODULES_MAP[type_.name]
                )
            logger.info("All objects updated")
        except Exception as e:
            logger.warning("The error during Widget Categories Updating - %s", e)
            raise


@templates_app.command("update_time_period_filters_for_existing_charts")
def update_time_period_filters_for_existing_charts():
    session = SessionLocal()
    try:
        with open(
            "core/data_migrations/dev_dashboard_data.json", encoding="utf-8"
        ) as json_file:
            data = json.loads(json_file.read())

        for dashboard_template in data.get("dashboard_templates", []):
            dashboard_template_schema = DashboardTemplateForDataMigrationDto(
                **dashboard_template
            )
            dashboard_template_instance = (
                session.query(DashboardTemplate)
                .where(
                    DashboardTemplate.external_id
                    == dashboard_template_schema.external_id
                )
                .first()
            )
            if not dashboard_template_instance:
                continue

            for widget_template in dashboard_template.get("widget_templates", []):
                widget_settings_schema = SettingsForDataMigrationDto(
                    **widget_template.get("settings")
                )
                widget_template_schema = WidgetTemplateForDataMigrationDto(
                    **widget_template
                )
                if widget_template_schema.type_id != 3:
                    continue

                if not widget_settings_schema.time_period_filters:
                    continue

                time_period_filters = [
                    tpf.dict() for tpf in widget_settings_schema.time_period_filters
                ]

                dashboard_ids = (
                    session.query(Dashboard.id)
                    .where(
                        and_(
                            Dashboard.dashboard_template_id
                            == dashboard_template_instance.id,
                            Dashboard.deleted.is_(False),
                        )
                    )
                    .scalar_subquery()
                )

                widget_ids = (
                    session.query(Widget.id)
                    .where(
                        and_(
                            Widget.dashboard_id.in_(dashboard_ids),
                            Widget.name == widget_template_schema.name,
                            Widget.type_id == 3,
                            Widget.deleted.is_(False),
                        )
                    )
                    .scalar_subquery()
                )

                widget_settings_query = session.query(WidgetSettings).where(
                    WidgetSettings.widget_id.in_(widget_ids)
                )

                widget_settings_query.update(
                    {"time_period_filters": time_period_filters}
                )

                logger.info(
                    "Updated settings for widget %s updates count: %s",
                    widget_template_schema.name,
                    widget_settings_query.count(),
                )

            session.commit()
    except Exception as exp:
        logger.warning("Failed to update widget settings: %s", exp)
        session.rollback()
    finally:
        session.close()
