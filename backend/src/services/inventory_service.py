from random import Random

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, sessionmaker

from src.core.database import Ingredient
from src.schemas.inventory import RecipeIngredient, Unit
from src.services.catalogue import CATALOGUE

RANDOM_INGREDIENT_COUNT = 9


class InventoryError(Exception):
    pass


def normalise(name: str) -> str:
    return name.strip().lower()


def find_ingredient(session: Session, name: str) -> Ingredient | None:
    return session.scalar(select(Ingredient).where(Ingredient.name == normalise(name)))


def change_quantity(session: Session, name: str, change: int) -> None:
    ingredient = find_ingredient(session, name)
    if ingredient is None:
        raise InventoryError(f"{name} is not in the inventory")

    new_quantity = ingredient.quantity + change
    if new_quantity < 0:
        raise InventoryError(
            f"there are only {ingredient.quantity} {ingredient.unit} of {ingredient.name}"
        )

    if new_quantity == 0:
        session.delete(ingredient)
    else:
        ingredient.quantity = new_quantity


class InventoryService:
    def __init__(self, session_factory: sessionmaker):
        self.session_factory = session_factory

    def read_inventory(self) -> list[Ingredient]:
        with self.session_factory() as session:
            return list(session.scalars(select(Ingredient).order_by(Ingredient.name)))

    def add_ingredient(self, name: str, quantity: int, unit: Unit) -> None:
        if quantity <= 0:
            raise InventoryError("the quantity must be greater than zero")

        with self.session_factory.begin() as session:
            if find_ingredient(session, name):
                raise InventoryError(
                    f"{name} is already in the inventory, use update_quantity"
                )
            session.add(Ingredient(name=normalise(name), quantity=quantity, unit=unit))

    def update_quantity(self, name: str, change: int) -> None:
        with self.session_factory.begin() as session:
            change_quantity(session, name, change)

    def check_ingredients(self, items: list[RecipeIngredient]) -> None:
        with self.session_factory() as session:
            for item in items:
                change_quantity(session, item.name, -item.quantity)
            session.rollback()

    def use_ingredients(self, items: list[RecipeIngredient]) -> None:
        with self.session_factory.begin() as session:
            for item in items:
                change_quantity(session, item.name, -item.quantity)

    def clear_inventory(self) -> None:
        with self.session_factory.begin() as session:
            session.execute(delete(Ingredient))

    def fill_random(self, seed: int | None = None) -> None:
        random = Random(seed)
        ingredients = [
            Ingredient(
                name=item.name,
                quantity=random.randint(item.minimum, item.maximum),
                unit=item.unit,
            )
            for item in random.sample(CATALOGUE, RANDOM_INGREDIENT_COUNT)
        ]
        with self.session_factory.begin() as session:
            session.add_all(ingredients)
