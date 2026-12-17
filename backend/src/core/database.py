from sqlalchemy import CheckConstraint, Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class Ingredient(Base):
    __tablename__ = "ingredients"
    __table_args__ = (CheckConstraint("quantity >= 0"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    quantity: Mapped[int]
    unit: Mapped[str]


def create_tables(engine: Engine) -> None:
    Base.metadata.create_all(engine)


def build_session_factory(database_url: str) -> sessionmaker:
    engine = create_engine(database_url)
    create_tables(engine)
    return sessionmaker(engine, expire_on_commit=False)
