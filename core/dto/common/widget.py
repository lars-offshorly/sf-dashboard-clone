from core.dto import AbstractBaseDto


class CustomDataSourceDto(AbstractBaseDto):
    id: str
    name: str
    data: str | int
