from typing import Optional, Any, Union, TypeVar, Generic

from pydantic.main import BaseModel

from core.exceptions import ValidationError

S = TypeVar("S", bound=BaseModel)


class BaseService:
    def __init__(self, repository) -> None:
        self._repository = repository

    def get_list(self, schema, eager=False):
        return self._repository.list(schema, eager)

    def get_by_id(self, id_: int):
        return self._repository.read_by_id(id_)

    def add(self, schema):
        return self._repository.create(schema)

    def patch(self, id_: int, schema):
        return self._repository.update(id_, schema)

    def patch_attr(self, id_: int, attr: str, value):
        return self._repository.update_attr(id_, attr, value)

    def put_update(self, id_: int, schema):
        return self._repository.whole_update(id_, schema)

    def remove_by_id(self, id_):
        return self._repository.delete_by_id(id_)

    def filter_by_dict(self, filter_dict: dict):
        return self._repository.filter_by_dict(filter_dict)

    def bulk_delete(self, ids: list[int]):
        return self._repository.bulk_delete(ids)

    def bulk_update(self, schema: Union[list[dict], list[S]]):
        schema_as_dict = []
        for s in schema:
            if isinstance(s, BaseModel):
                s = s.dict(exclude_none=True)
            schema_as_dict.append(s)
        return self._repository.bulk_update(schema_as_dict)

    def _ensure_name_unique(
        self, created_by: int, name: str, exclude_id: Optional[int] = None
    ):
        filters_kwargs = {"created_by": created_by}
        if exclude_id is not None:
            filters_kwargs["id__ne"] = exclude_id

        duplicates = (
            self.filter_by_dict(filters_kwargs)
            .filter(self._repository.model.name == name)
            .all()
        )
        if duplicates:
            raise ValidationError(detail=f"Object with name '{name}' already exists.")
