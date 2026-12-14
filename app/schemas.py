from pydantic import BaseModel, Field, SecretStr

class RecipeCreate(BaseModel):
    title: str = Field(min_length=1)
    ingredients: list[str] = Field(min_length=1)
    steps: list[str] = Field(min_length=1)


class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: SecretStr = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: SecretStr = Field(min_length=8, max_length=128)


class RecipeRead(RecipeCreate):
    id: int
    creator_id: int