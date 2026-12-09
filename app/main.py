from fastapi import Depends, FastAPI

from .schemas import RecipeCreate

from sqlalchemy import text
from sqlalchemy.orm import Session

from .database import get_db

app = FastAPI()

@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.post("/recipes/validate")
def validate_recipe(recipe: RecipeCreate):
    return recipe