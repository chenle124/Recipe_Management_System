from pydantic import BaseModel, Field, SecretStr, StringConstraints

from typing import Annotated


class RecipeCreate(BaseModel):
    title: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    ]
    ingredients: list[str] = Field(min_length=1)
    steps: list[str] = Field(min_length=1)


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: SecretStr = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: SecretStr = Field(min_length=8, max_length=128)


class RecipeRead(RecipeCreate):
    id: int
    creator_id: int