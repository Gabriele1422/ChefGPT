from langchain.tools import BaseTool, tool
from tavily import AsyncTavilyClient

from src.schemas.inventory import RecipeIngredient, Unit
from src.services.image_service import ImageService
from src.services.inventory_service import InventoryService

MAX_SEARCH_RESULTS = 4


def build_agent_tools(
    inventory: InventoryService,
    images: ImageService,
    tavily: AsyncTavilyClient,
) -> list[BaseTool]:

    @tool
    async def read_inventory() -> str:
        """List every ingredient in the inventory with its quantity and unit."""
        ingredients = inventory.read_inventory()
        if not ingredients:
            return "The inventory is empty"
        return "\n".join(
            f"{item.name}: {item.quantity} {item.unit}" for item in ingredients
        )

    @tool
    async def add_ingredient(name: str, quantity: int, unit: Unit) -> str:
        """Add a new ingredient to the inventory, after the user confirms."""
        inventory.add_ingredient(name, quantity, unit)
        return f"Added {quantity} {unit} of {name}"

    @tool
    async def update_quantity(name: str, change: int) -> str:
        """Change the quantity of an ingredient already in the inventory.

        A positive change adds to the quantity and a negative change removes from it.
        """
        inventory.update_quantity(name, change)
        return f"Changed {name} by {change}"

    @tool
    async def search_web(query: str) -> str:
        """Search the web for recipes or information you do not have."""
        response = await tavily.search(query, max_results=MAX_SEARCH_RESULTS)
        return "\n\n".join(
            f"{result['title']}\n{result['url']}\n{result['content']}"
            for result in response["results"]
        )

    @tool(response_format="content_and_artifact")
    async def cook_recipe(
        name: str, ingredients: list[RecipeIngredient]
    ) -> tuple[str, str]:
        """Cook a recipe after the user accepts it.

        Shows a picture of the dish and deducts the ingredients from the inventory.
        """
        inventory.check_ingredients(ingredients)
        picture = await images.draw_dish(name)
        inventory.use_ingredients(ingredients)
        return "Recipe cooked", picture

    return [read_inventory, add_ingredient, update_quantity, search_web, cook_recipe]
