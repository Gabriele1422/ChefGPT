from typing import NamedTuple

from src.schemas.inventory import Unit


class CatalogueItem(NamedTuple):
    name: str
    unit: Unit
    minimum: int
    maximum: int


CATALOGUE = [
    CatalogueItem("eggs", "pcs", 2, 12),
    CatalogueItem("courgettes", "pcs", 1, 5),
    CatalogueItem("tomatoes", "pcs", 2, 8),
    CatalogueItem("onions", "pcs", 1, 6),
    CatalogueItem("carrots", "pcs", 2, 8),
    CatalogueItem("potatoes", "pcs", 2, 10),
    CatalogueItem("peppers", "pcs", 1, 4),
    CatalogueItem("lemons", "pcs", 1, 4),
    CatalogueItem("rice", "g", 200, 1000),
    CatalogueItem("pasta", "g", 250, 1000),
    CatalogueItem("flour", "g", 200, 1000),
    CatalogueItem("chicken breast", "g", 200, 800),
    CatalogueItem("parmesan", "g", 50, 300),
    CatalogueItem("butter", "g", 50, 250),
    CatalogueItem("spinach", "g", 100, 400),
    CatalogueItem("milk", "ml", 250, 1000),
    CatalogueItem("cream", "ml", 100, 500),
    CatalogueItem("olive oil", "ml", 100, 750),
]
