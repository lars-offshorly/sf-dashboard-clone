from contextlib import contextmanager
from typing import Generator, Iterator

from fastapi import HTTPException, Depends
from sqlalchemy import Boolean, Column, DateTime, Integer, Text, create_engine, func
from sqlalchemy.exc import TimeoutError
from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import Session, scoped_session, sessionmaker

from core.conf import settings, current_tenant_schema
from core.util.tenant_utils import TenantSession


@as_declarative()
class Base:
    # Generate __tablename__ automatically
    @declared_attr  # type: ignore
    def __tablename__(cls) -> str:
        class_name = cls.__name__  # type: ignore
        new_class_name = class_name[0].lower()
        for letter in class_name[1:]:
            if letter.isupper():
                new_class_name += "_" + letter.lower()
            else:
                new_class_name += letter
        return new_class_name

    id = Column(Integer, primary_key=True, index=True)
    is_active = Column(Boolean, default=True)
    deleted = Column(Boolean, default=False)
    description = Column(Text, default="")

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    def save(self, db, obj):
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def __repr__(self):
        return f"<{self.__class__.__name__}({self.id})>"

    def __str__(self):
        return self.__repr__()


class Database:
    def __init__(self, db_url) -> None:
        self._engine = create_engine(db_url, echo=True)
        self._session_factory = scoped_session(
            sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self._engine,
            ),
        )

    @contextmanager
    def session(self) -> Generator[Session, None, None]:
        session: Session = self._session_factory()
        try:
            yield session
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()


engine = create_engine(
    url=settings.DATABASE_URL,  # type: ignore
    pool_pre_ping=True,
    pool_size=2,
    max_overflow=5,
    pool_timeout=30,
    pool_recycle=1800,
)

SessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine, class_=TenantSession
)


def get_db() -> Generator[TenantSession, None, None]:
    db = SessionLocal()
    try:
        db.next_schema(current_tenant_schema.get())
        yield db
    except TimeoutError:
        raise HTTPException(
            status_code=503,
            detail="Database connection timed out. Please try again later.",
        )
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


@contextmanager
def get_session() -> Iterator[TenantSession]:
    db = SessionLocal()
    try:
        db.next_schema(current_tenant_schema.get())
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
