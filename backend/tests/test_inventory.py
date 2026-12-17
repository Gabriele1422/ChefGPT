import pytest

from src.schemas.inventory import RecipeIngredient
from src.services.inventory_service import InventoryError


def stock(inventory) -> dict[str, int]:
    return {item.name: item.quantity for item in inventory.read_inventory()}


def test_names_are_saved_in_lowercase(inventory):
    inventory.add_ingredient(" Eggs ", 6, "pcs")
    assert stock(inventory) == {"eggs": 6}


def test_an_ingredient_cannot_be_added_twice(inventory):
    inventory.add_ingredient("eggs", 6, "pcs")
    with pytest.raises(InventoryError, match="already in the inventory"):
        inventory.add_ingredient("Eggs", 2, "pcs")


def test_update_quantity_adds_and_removes(inventory):
    inventory.add_ingredient("eggs", 6, "pcs")
    inventory.update_quantity("eggs", 6)
    inventory.update_quantity("eggs", -2)
    assert stock(inventory) == {"eggs": 10}


def test_an_ingredient_that_reaches_zero_is_deleted(inventory):
    inventory.add_ingredient("eggs", 6, "pcs")
    inventory.update_quantity("eggs", -6)
    assert stock(inventory) == {}


def test_a_quantity_never_drops_below_zero(inventory):
    inventory.add_ingredient("eggs", 7, "pcs")
    with pytest.raises(InventoryError, match="there are only 7 pcs of eggs"):
        inventory.update_quantity("eggs", -8)
    assert stock(inventory) == {"eggs": 7}


def test_use_ingredients_deducts_all_or_none(inventory):
    inventory.add_ingredient("eggs", 6, "pcs")
    inventory.add_ingredient("rice", 100, "g")
    recipe = [
        RecipeIngredient(name="eggs", quantity=2),
        RecipeIngredient(name="rice", quantity=300),
    ]
    with pytest.raises(InventoryError):
        inventory.use_ingredients(recipe)
    assert stock(inventory) == {"eggs": 6, "rice": 100}


def test_check_ingredients_changes_nothing(inventory):
    inventory.add_ingredient("eggs", 6, "pcs")
    inventory.check_ingredients([RecipeIngredient(name="eggs", quantity=6)])
    assert stock(inventory) == {"eggs": 6}


def test_reset_with_the_same_seed_gives_the_same_inventory(client):
    request = {"random": True, "seed": 42}
    first = client.post("/inventory/reset", json=request).json()
    second = client.post("/inventory/reset", json=request).json()
    assert first == second
    assert first == client.get("/inventory").json()


def test_reset_empties_the_inventory(client, inventory):
    inventory.add_ingredient("eggs", 6, "pcs")
    assert client.post("/inventory/reset", json={}).json() == []
