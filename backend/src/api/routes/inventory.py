from fastapi import APIRouter

from src.api.dependencies import InventoryServiceDep
from src.schemas.inventory import IngredientResponse, ResetRequest

inventory_router = APIRouter(tags=["inventory"])


@inventory_router.get("/inventory", response_model=list[IngredientResponse])
def get_inventory(inventory_service: InventoryServiceDep):
    return inventory_service.read_inventory()


@inventory_router.post("/inventory/reset", response_model=list[IngredientResponse])
def reset_inventory(request: ResetRequest, inventory_service: InventoryServiceDep):
    inventory_service.clear_inventory()
    if request.random:
        inventory_service.fill_random(request.seed)
    return inventory_service.read_inventory()
