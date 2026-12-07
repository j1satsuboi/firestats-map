import os
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import Float, Integer, String, URL, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

DEFAULT_DB = Path(__file__).parent / 'data' / 'fires.db'


class Base(DeclarativeBase):
    pass


class Fire(Base):
    __tablename__ = 'fires'

    year: Mapped[int] = mapped_column(Integer, primary_key=True)
    number: Mapped[int] = mapped_column(Integer, primary_key=True)
    district: Mapped[str] = mapped_column(String)
    cause: Mapped[str] = mapped_column(String)
    area: Mapped[float] = mapped_column(Float)
    reported_at: Mapped[str] = mapped_column(String)
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)

    def as_dict(self):
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}


@contextmanager
def session_scope(db_path=None):
    path = Path(db_path or os.environ.get('FIRE_DB', str(DEFAULT_DB)))
    path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(URL.create('sqlite', database=str(path)))
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session, session.begin():
            yield session
    finally:
        engine.dispose()
