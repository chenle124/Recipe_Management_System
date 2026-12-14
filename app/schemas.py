from pydantic import BaseModel, ConfigDict, Field, field_validator, HttpUrl, SecretStr, StringConstraints

from typing import Annotated

from datetime import datetime


class RecipeCreate(BaseModel):
    title: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
    ]

    ingredients: list[str] = Field(min_length=1)
    steps: list[str] = Field(min_length=1)

    description: str | None = Field(default=None, max_length=1000)
    source: str | None = None
    url: HttpUrl | None = None


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: SecretStr = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: SecretStr = Field(min_length=8, max_length=128)


class RecipeRead(RecipeCreate):
    id: int
    creator_id: int

    created_at: datetime | None
    updated_at: datetime | None


class RecipeSummary(BaseModel):
    id: int
    title: str
    creator_id: int


class RecipeUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ] | None = None
    description: str | None = Field(default=None, max_length=1000)
    source: str | None = None
    url: HttpUrl | None = None

    @field_validator("title")
    @classmethod
    def reject_null_title(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("标题不能为 null")
        return value