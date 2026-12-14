"""Намеренно ошибочный локатор: сохраняет реальный скриншот и код возврата 1."""

from playwright.sync_api import Error, expect, sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    page.goto("http://127.0.0.1:5050")
    page.screenshot(path="coursework/evidence/catalog.png", full_page=True)
    try:
        expect(page.get_by_role("heading", name="Несуществующий товар")).to_be_visible(timeout=1000)
    except (AssertionError, Error) as error:
        page.screenshot(path="coursework/evidence/ui-negative-control.png", full_page=True)
        print("Ожидаемое падение проверки ошибочного локатора:", error)
        browser.close()
        raise SystemExit(1) from error
    browser.close()
    raise SystemExit("Контроль не сработал: неверный локатор найден")
