import pytest

from coursework.trailshop.app import create_app
from coursework.trailshop.storage import connect


@pytest.fixture
def app(tmp_path):
    return create_app(
        {"TESTING": True, "SECRET_KEY": "test-only-key", "DATABASE": str(tmp_path / "shop.db")}
    )


@pytest.fixture
def client(app):
    return app.test_client()


def post(client, path, **data):
    client.get("/")
    with client.session_transaction() as state:
        data["csrf"] = state["csrf"]
    return client.post(path, data=data)


def account(client, email="walker@example.org"):
    post(client, "/register", email=email, password="Mountain2026")
    return post(client, "/login", email=email, password="Mountain2026")


def test_full_purchase(client, app):
    assert account(client).status_code == 302
    assert post(client, "/cart/compass", quantity="2").status_code == 302
    assert "2400" in client.get("/cart").text
    assert (
        post(client, "/checkout", address="Москва, Лесная улица, 10", total="1").status_code == 302
    )
    assert "2400" in client.get("/orders").text
    assert "Корзина пуста" in client.get("/cart").text
    assert post(client, "/checkout", address="Москва, Лесная улица, 10").status_code == 400
    with connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT count(*) FROM orders").fetchone()[0] == 1
    post(client, "/logout")
    assert client.get("/orders").status_code == 302


def test_auth_validation(client):
    assert client.get("/register").status_code == 200
    assert client.get("/login").status_code == 200
    assert post(client, "/register", email="bad", password="x").status_code == 400
    account(client)
    assert (
        post(client, "/register", email="WALKER@example.org", password="Mountain2026").status_code
        == 409
    )
    assert post(client, "/login", email="walker@example.org", password="wrong").status_code == 401
    assert post(client, "/login", email="missing@example.org", password="wrong").status_code == 401


@pytest.mark.parametrize("route", ["/cart", "/orders"])
def test_guest_redirect(client, route):
    assert client.get(route).location.endswith("/login")


def test_csrf_and_quantity(client):
    assert client.post("/logout").status_code == 400
    assert post(client, "/cart/lamp", quantity="1").status_code == 302
    account(client)
    for value in ["no", "0", "-1", "21"]:
        assert post(client, "/cart/lamp", quantity=value).status_code == 400
    assert post(client, "/cart/missing", quantity="1").status_code == 400
    post(client, "/cart/lamp", quantity="2")
    assert post(client, "/checkout", address="x").status_code == 400
    post(client, "/remove/lamp")
    post(client, "/remove/lamp")
    assert "Корзина пуста" in client.get("/cart").text


def test_search_isolation_and_persistence(client, app):
    assert "Компас" in client.get("/?q=Компас").text
    account(client)
    post(client, "/cart/lamp", quantity="1")
    post(client, "/checkout", address="Казань, улица Полевая, 22")
    second = app.test_client()
    account(second, "other@example.org")
    assert "Заказов пока нет" in second.get("/orders").text
    restarted = create_app(dict(app.config)).test_client()
    post(restarted, "/login", email="walker@example.org", password="Mountain2026")
    assert "1800" in restarted.get("/orders").text
    with connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT password FROM users LIMIT 1").fetchone()[0] != "Mountain2026"
