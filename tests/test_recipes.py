import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import get_db
from app.main import app
from app.models import Base

from contextlib import closing
import sqlite3


@pytest.fixture #`fixture` 是 pytest 在测试前运行的准备函数
def client(tmp_path):
    db_path = tmp_path / "test_recipes.db" #`tmp_path` 是 pytest 为这次测试分配的目录
    engine = create_engine(f"sqlite:///{db_path.as_posix()}") #指向这个目录里的 test_recipes.db
    Base.metadata.create_all(engine) #用已有的 User、`Recipe` 模型在里面建表

    def get_test_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = get_test_db #会让 FastAPI 改用 get_test_db()，因此它们拿到的是临时数据库的会话
    try:
        with TestClient(app) as test_client:
            yield test_client #先把准备好的客户端交给测试
    finally: #移除依赖替换并释放数据库连接
        app.dependency_overrides.pop(get_db, None)
        engine.dispose()


def test_create_recipe_requires_login(client):
    response = client.post(
        "/recipes",
        json={
            "title": "番茄炒蛋",
            "ingredients": ["番茄", "鸡蛋"],
            "steps": ["炒鸡蛋", "加入番茄翻炒"],
        },
    )

    assert response.status_code == 401


def test_authenticated_user_can_create_recipe(client, monkeypatch, tmp_path): #`monkeypatch` 也是 pytest 提供的 fixture
    monkeypatch.setenv("JWT_SECRET_KEY", "a" * 64) #`setenv()` 为这次测试设置一把固定的签名密钥，测试结束后会自动恢复原来的环境变量

    account = {
        "username": "recipe_test_user",
        "password": "demo-pass-123",
    }
    registration = client.post("/users/register", json=account)
    assert registration.status_code == 201
    user_id = registration.json()["id"]

    login = client.post("/users/login", json=account)
    assert login.status_code == 200
    token = login.json()["access_token"]

    recipe = {
        "title": "番茄炒蛋",
        "ingredients": ["番茄", "鸡蛋"],
        "steps": ["炒鸡蛋", "加入番茄翻炒"],
    }
    response = client.post(
        "/recipes",
        json=recipe,
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201
    assert response.json()["creator_id"] == user_id

    recipe_id = response.json()["id"]

    with closing(sqlite3.connect(tmp_path / "test_recipes.db")) as connection:
        saved_recipe = connection.execute(
            "SELECT title, creator_id FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()

    assert saved_recipe == (recipe["title"], user_id)


def test_create_recipe_rejects_invalid_token(client, monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "a" * 64)

    response = client.post(
        "/recipes",
        json={
            "title": "番茄炒蛋",
            "ingredients": ["番茄", "鸡蛋"],
            "steps": ["炒鸡蛋", "加入番茄翻炒"],
        },
        headers={"Authorization": "Bearer not-a-jwt"},
    )

    assert response.status_code == 401


def test_register_rejects_duplicate_username(client):
    account = {
        "username": "duplicate_demo",
        "password": "demo-pass-123",
    }

    first = client.post("/users/register", json=account)
    assert first.status_code == 201

    second = client.post("/users/register", json=account)
    assert second.status_code == 409


def test_login_rejects_wrong_password(client, monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "a" * 64)
    account = {
        "username": "login_test_demo",
        "password": "demo-pass-123",
    }
    registration = client.post("/users/register", json=account)
    assert registration.status_code == 201

    response = client.post(
        "/users/login",
        json={"username": account["username"], "password": "wrong-pass"},
    )

    assert response.status_code == 401
    assert "access_token" not in response.json()


@pytest.fixture
def recipe_auth_headers(client, monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "a" * 64)
    account = {
        "username": "recipe_query_demo",
        "password": "demo-pass-123",
    }

    registration = client.post("/users/register", json=account)
    assert registration.status_code == 201

    login = client.post("/users/login", json=account)
    assert login.status_code == 200

    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_recipe_detail_search_and_pagination(client, recipe_auth_headers):
    recipe_ids = []
    for title in ("Tomato Eggs", "Chicken Soup"):
        created = client.post(
            "/recipes",
            json={"title": title, "ingredients": ["egg"], "steps": ["cook"]},
            headers=recipe_auth_headers,
        )
        assert created.status_code == 201
        recipe_ids.append(created.json()["id"])

    tomato_id, chicken_id = recipe_ids

    detail = client.get(f"/recipes/{tomato_id}")
    assert detail.status_code == 200
    assert detail.json()["title"] == "Tomato Eggs"

    first_page = client.get("/recipes", params={"limit": 1, "offset": 0})
    second_page = client.get("/recipes", params={"limit": 1, "offset": 1})
    assert first_page.status_code == second_page.status_code == 200
    assert [item["id"] for item in first_page.json()] == [chicken_id]
    assert [item["id"] for item in second_page.json()] == [tomato_id]

    search = client.get("/recipes", params={"q": "chick"})
    assert search.status_code == 200
    assert [item["id"] for item in search.json()] == [chicken_id]


def test_create_recipe_rejects_invalid_url(client, recipe_auth_headers):
    response = client.post(
        "/recipes",
        json={
            "title": "Invalid URL Demo",
            "ingredients": ["egg"],
            "steps": ["cook"],
            "url": "ftp://example.com/recipe",
        },
        headers=recipe_auth_headers,
    )

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", "url"]
        for error in response.json()["detail"]
    )
    assert client.get("/recipes").json() == []


def test_only_owner_can_update_and_delete_recipe(client, recipe_auth_headers):
    owner_headers = recipe_auth_headers
    created = client.post(
        "/recipes",
        json={
            "title": "Owner Recipe",
            "ingredients": ["egg"],
            "steps": ["cook"],
            "source": "Original source",
        },
        headers=owner_headers,
    )
    assert created.status_code == 201
    original = created.json()
    path = f"/recipes/{original['id']}"

    other_account = {
        "username": "other_recipe_user",
        "password": "demo-pass-123",
    }
    registration = client.post("/users/register", json=other_account)
    assert registration.status_code == 201

    login = client.post("/users/login", json=other_account)
    assert login.status_code == 200
    other_token = login.json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}

    patch = {"source": "Updated source"}
    assert client.patch(path, json=patch, headers=other_headers).status_code == 403
    assert client.delete(path, headers=other_headers).status_code == 403

    unchanged = client.get(path)
    assert unchanged.status_code == 200
    assert unchanged.json()["source"] == "Original source"

    updated = client.patch(path, json=patch, headers=owner_headers)
    assert updated.status_code == 200
    assert updated.json()["source"] == "Updated source"
    assert updated.json()["title"] == original["title"]
    assert updated.json()["created_at"] == original["created_at"]

    deleted = client.delete(path, headers=owner_headers)
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert client.get(path).status_code == 404