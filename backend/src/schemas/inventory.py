from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt

Unit = Literal["g", "ml", "pcs"]


class IngredientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    quantity: int
    unit: Unit


class ResetRequest(BaseModel):
    random: bool = False
    seed: int | None = None


class RecipeIngredient(BaseModel):
    name: str = Field(description="Name exactly as it appears in the inventory")
    quantity: PositiveInt = Field(description="Amount, in the unit of the inventory")
