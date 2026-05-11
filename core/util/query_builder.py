import datetime
from enum import Enum

from sqlalchemy import String, func, desc, asc, or_, Enum as SQLAlchemyEnum
from sqlalchemy.sql.expression import and_

SQLALCHEMY_QUERY_MAPPER = {
    "eq": "__eq__",
    "ne": "__ne__",
    "lt": "__lt__",
    "lte": "__le__",
    "gt": "__gt__",
    "gte": "__ge__",
}

ILIKE_FILTER_FIELDS = [
    "name",
]


def dict_to_sqlalchemy_filter_options(model_class, search_option_dict):  # noqa: C901
    # noqa: C901
    sql_alchemy_filter_options = []
    copied_dict = search_option_dict.copy()
    for key in search_option_dict:
        attr = getattr(model_class, key, None)
        if attr is None:
            continue
        option_from_dict = copied_dict.pop(key)
        if type(option_from_dict) in [int, float, datetime.date]:
            sql_alchemy_filter_options.append(attr == option_from_dict)
        elif type(option_from_dict) in [str] and key not in ILIKE_FILTER_FIELDS:
            sql_alchemy_filter_options.append(attr.like("%" + option_from_dict + "%"))
        elif type(option_from_dict) in [str] and key in ILIKE_FILTER_FIELDS:
            sql_alchemy_filter_options.append(attr.ilike("%" + option_from_dict + "%"))
        elif type(option_from_dict) in [bool]:
            sql_alchemy_filter_options.append(attr.is_(option_from_dict))
        elif isinstance(option_from_dict, Enum):
            sql_alchemy_filter_options.append(attr == option_from_dict)

    for custom_option in copied_dict:
        if "__" not in custom_option:
            continue
        key, command = custom_option.split("__")
        attr = getattr(model_class, key, None)
        if attr is None:
            continue
        option_from_dict = copied_dict[custom_option]
        if command == "in":
            if str(getattr(attr, "type", "")) == "ARRAY":
                sql_alchemy_filter_options.append(attr.contains(list(option_from_dict)))
            else:
                sql_alchemy_filter_options.append(attr.in_([option for option in option_from_dict]))  # type: ignore
        elif command == "not_in":
            sql_alchemy_filter_options.append(attr.notin_([option for option in option_from_dict]))  # type: ignore
        elif command in SQLALCHEMY_QUERY_MAPPER.keys():
            sql_alchemy_filter_options.append(
                getattr(attr, SQLALCHEMY_QUERY_MAPPER[command])(option_from_dict)
            )
        elif command == "isnull":
            bool_command = "__eq__" if option_from_dict else "__ne__"
            sql_alchemy_filter_options.append(getattr(attr, bool_command)(None))
        elif command == "overlaps":
            if str(getattr(attr, "type", "")) == "ARRAY":
                sql_alchemy_filter_options.append(
                    or_(attr == [], attr.overlap(list(option_from_dict)))
                )
    return and_(True, *sql_alchemy_filter_options)


def get_order_attr(model, field):
    if (
        field[0] != "-"
        and hasattr(model, field)
        or field[0] == "-"
        and hasattr(model, field[1:])
    ):
        if field.startswith("-"):
            column = getattr(model, field[1:])
            column_type = model.__table__.columns[field[1:]].type
            if not isinstance(column_type, SQLAlchemyEnum) and isinstance(
                column_type, String
            ):
                column = func.lower(column)
            return desc(column)
        else:
            column = getattr(model, field)
            column_type = model.__table__.columns[field].type
            if not isinstance(column_type, SQLAlchemyEnum) and isinstance(
                column_type, String
            ):
                column = func.lower(column)
            return asc(column)
    return None
