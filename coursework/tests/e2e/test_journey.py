"""Page Object отделяет действия пользователя от ожиданий сценария."""

import re
import uuid

from playwright.sync_api import expect


class TrailPages:
    def __init__(self, page):
        self.page = page

    def register(self, email):
        self.page.goto("http://127.0.0.1:5050/register")
        self.credentials(email)
        self.page.get_by_role("button", name="Создать аккаунт").click()

    def credentials(self, email, password="Mountain2026"):
        self.page.get_by_label("Email").fill(email)
        self.page.get_by_label("Пароль").fill(password)

    def login(self, email):
        self.credentials(email)
        self.page.get_by_role("button", name="Войти в магазин").click()

    def search(self, text):
        self.page.get_by_label("Найти снаряжение").fill(text)
        self.page.get_by_role("button", name="Найти", exact=True).click()


def identity():
    return f"walker-{uuid.uuid4().hex}@example.org"


def test_registration(page):
    shop = TrailPages(page)
    shop.register(identity())
    expect(page.get_by_role("status")).to_have_text("Аккаунт создан. Войдите в магазин")


def test_login_logout(page):
    shop = TrailPages(page)
    email = identity()
    shop.register(email)
    shop.login(email)
    expect(page.get_by_role("link", name="Мои заказы")).to_be_visible()
    page.get_by_role("button", name="Выйти").click()
    expect(page.get_by_role("link", name="Войти", exact=True)).to_be_visible()
    page.goto("http://127.0.0.1:5050/orders")
    expect(page).to_have_url(re.compile("/login$"))


def test_search(page):
    page.goto("http://127.0.0.1:5050")
    shop = TrailPages(page)
    shop.search("компас")
    expect(page.locator("article")).to_have_count(1)
    expect(page.get_by_role("heading", name="Компас Север")).to_be_visible()
    shop.search("несуществующий")
    expect(page.get_by_text("Ничего не найдено")).to_be_visible()


def test_cart_remove(page):
    shop = TrailPages(page)
    email = identity()
    shop.register(email)
    shop.login(email)
    shop.search("Термос")
    page.get_by_role("button", name="В корзину").click()
    expect(page.get_by_role("heading", name="Итого: 2400 ₽")).to_be_visible()
    page.get_by_role("button", name="Убрать").click()
    expect(page.get_by_text("Корзина пуста")).to_be_visible()


def test_checkout(page):
    shop = TrailPages(page)
    email = identity()
    shop.register(email)
    shop.login(email)
    shop.search("Рюкзак")
    page.get_by_role("button", name="В корзину").click()
    page.get_by_label("Адрес доставки").fill("Москва, улица Путешествий, 12")
    page.get_by_role("button", name="Оформить заказ").click()
    expect(page.get_by_role("heading", name=re.compile("Заказ № .* принят"))).to_be_visible()
    expect(page.get_by_text("6500 ₽", exact=False)).to_be_visible()
    page.screenshot(path="coursework/evidence/ui-success.png", full_page=True)
    page.get_by_role("link", name="Моя корзина").click()
    expect(page.get_by_text("Корзина пуста")).to_be_visible()


def test_wrong_password(page):
    page.goto("http://127.0.0.1:5050/login")
    TrailPages(page).credentials(identity(), "Wrong2026")
    page.get_by_role("button", name="Войти в магазин").click()
    expect(page.get_by_role("status")).to_have_text("Неверные учётные данные")
