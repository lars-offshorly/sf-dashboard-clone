from sqlalchemy import Column, Index, Integer, text


class AuditMixin:
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)


class DataMigrationMixin:
    external_id = Column(Integer)
