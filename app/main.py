from fastapi import Depends, FastAPI, HTTPException, Query, Response
from .schemas import RecipeCreate, UserLogin, UserRegister, RecipeRead, RecipeSummary, RecipeUpdate

from sqlalchemy import text, select
from sqlalchemy.orm import Session

from .database import get_db

from sqlalchemy.dialects.sqlite import insert

from .models import Recipe, User
from .security import create_access_token, hash_password

from .auth import authenticate_user, get_current_user

from datetime import datetime, timezone

app = FastAPI()

@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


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


@app.post("/users/login")
def login_user(data: UserLogin, db: Session = Depends(get_db)):
    user = authenticate_user(
        db, data.username, data.password.get_secret_value()
    )

    if user is None:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    token = create_access_token(user.id) #用查到的用户 ID 签发 JWT
    return {"access_token": token, "token_type": "bearer"} #`token_type: "bearer"表示客户端后续会通过Authorization: Bearer <令牌>` 携带它


@app.get("/users/me")
def read_me(user: User = Depends(get_current_user)):
    created_at = user.created_at
    if created_at is not None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    return {
        "id": user.id,
        "username": user.username,
        "created_at": created_at,
    }


@app.post("/recipes", status_code=201, response_model=RecipeRead)
def create_recipe(
    data: RecipeCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    url = str(data.url) if data.url is not None else None

    now = datetime.now(timezone.utc)
    stored_time = now.replace(tzinfo=None)
    
    recipe = Recipe(
        title=data.title,
        ingredients=data.ingredients,
        steps=data.steps,
        creator_id=user.id,

        description=data.description,
        source=data.source,
        url=url,

        created_at=stored_time,
        updated_at=stored_time,
    )
    db.add(recipe) #把对象交给会话
    db.flush() #执行插入
    recipe_id = recipe.id
    db.commit()

    return {
        "id": recipe_id,
        "title": data.title,
        "ingredients": data.ingredients,
        "steps": data.steps,
        "creator_id": user.id,

        "description": data.description,
        "source": data.source,
        "url": url,

        "created_at": now,
        "updated_at": now,
    }


@app.get("/recipes", response_model=list[RecipeSummary])
def list_recipes(
    q: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    statement = select(Recipe.id, Recipe.title, Recipe.creator_id)

    if q and q.strip():
        statement = statement.where(
            Recipe.title.icontains(q.strip(), autoescape=True)
        )

    statement = (
        statement
        .order_by(Recipe.created_at.desc(), Recipe.id.desc())
        .offset(offset)
        .limit(limit)
    )

    return db.execute(statement).mappings().all()


@app.get("/recipes/{recipe_id}", response_model=RecipeRead)
def read_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="菜谱不存在")
    return recipe_to_response(recipe)


def recipe_to_response(recipe: Recipe):
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "steps": recipe.steps,
        "description": recipe.description,
        "source": recipe.source,
        "url": recipe.url,
        "creator_id": recipe.creator_id,
        "created_at": (
            recipe.created_at.replace(tzinfo=timezone.utc)
            if recipe.created_at is not None else None
        ),
        "updated_at": (
            recipe.updated_at.replace(tzinfo=timezone.utc)
            if recipe.updated_at is not None else None
        ),
    }


@app.get("/users/me/recipes", response_model=list[RecipeSummary])
def list_my_recipes(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    statement = (
        select(Recipe.id, Recipe.title, Recipe.creator_id)
        .where(Recipe.creator_id == user.id)
        .order_by(Recipe.created_at.desc(), Recipe.id.desc())
    )
    return db.execute(statement).mappings().all()


@app.patch("/recipes/{recipe_id}", response_model=RecipeRead)
def update_recipe(
    recipe_id: int,
    data: RecipeUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="菜谱不存在")
    if recipe.creator_id != user.id:
        raise HTTPException(status_code=403, detail="只能修改自己发布的菜谱")

    changes = data.model_dump(exclude_unset=True, mode="json")
    if changes:
        for field, value in changes.items():
            setattr(recipe, field, value)
        recipe.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.commit()

    return recipe_to_response(recipe)


@app.delete("/recipes/{recipe_id}", status_code=204, response_class=Response)
def delete_recipe(
    recipe_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    recipe = db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="菜谱不存在")
    if recipe.creator_id != user.id:
        raise HTTPException(status_code=403, detail="只能删除自己发布的菜谱")

    db.delete(recipe)
    db.commit()
    return Response(status_code=204)