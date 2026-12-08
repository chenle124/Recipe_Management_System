from pydantic import BaseModel, Field

class RecipeCreate(BaseModel):
    title: str = Field(min_length=1)
    ingredients: list[str] = Field(min_length=1)
    steps: list[str] = Field(min_length=1)