from fastapi.testclient import TestClient

from app.main import app


def test_create_recipe_requires_login():
    client = TestClient(app)

    response = client.post(
        "/recipes",
        json={
            "title": "番茄炒蛋",
            "ingredients": ["番茄", "鸡蛋"],
            "steps": ["炒鸡蛋", "加入番茄翻炒"],
        },
    )

    assert response.status_code == 401