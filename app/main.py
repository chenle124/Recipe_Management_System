from fastapi import Depends, FastAPI, HTTPException
from .schemas import RecipeCreate, UserRegister

from sqlalchemy import text
from sqlalchemy.orm import Session

from .database import get_db

from sqlalchemy.dialects.sqlite import insert

from .models import User
from .security import hash_password

app = FastAPI()

@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.post("/recipes/validate")
def validate_recipe(recipe: RecipeCreate):
    return recipe


@app.post("/users/register", status_code=201)
def register_user(data: UserRegister, db: Session = Depends(get_db)):
    statement = (
        insert(User)
        .values(
            username=data.username,
            password_hash=hash_password(data.password.get_secret_value()),
        )
        .on_conflict_do_nothing(index_elements=[User.username])
        .returning(User.id, User.username)
    )

    created_user = db.execute(statement).one_or_none()
    if created_user is None:
        raise HTTPException(status_code=409, detail="用户名已存在")

    db.commit()
    return {"id": created_user.id, "username": created_user.username}