from fastapi import FastAPI

from .schemas import RecipeCreate

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/recipes/validate")
def validate_recipe(recipe: RecipeCreate):
    return recipe