"""Check keyboard navigation and axe rules in Chromium with synthetic data."""

import os
import shutil
from pathlib import Path

from playwright.sync_api import Page, expect, sync_playwright

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:4200")
AXE = Path("frontend/node_modules/axe-core/axe.min.js").read_text()
CHECK = """
async () => (await axe.run({
  runOnly: {type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa']}
})).violations.map(violation => ({
  rule: violation.id,
  targets: violation.nodes.map(node => node.target)
}))
"""


def audit(page: Page, name: str) -> None:
    page.evaluate(AXE)
    violations = page.evaluate(CHECK)
    assert not violations, f"{name}: {violations}"


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(
        viewport={"width": 1280, "height": 900}, reduced_motion="reduce"
    )
    page.goto(BASE_URL)
    page.locator(".ring").wait_for()
    page.keyboard.press("Tab")
    expect(page.get_by_role("link", name="Ir para o conteúdo")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", level=1)).to_be_focused()
    assert "#main-content" not in page.url
    audit(page, "dashboard")

    for route in (
        "Dados",
        "Exploração",
        "Auditoria",
        "Limpeza",
        "Histórico",
        "Relatórios",
    ):
        page.get_by_role("link", name=route, exact=True).click()
        expect(page.get_by_role("heading", level=1)).to_be_focused()
        if route == "Exploração":
            page.locator("dl-exploration .barlayer").first.wait_for()
        audit(page, route)

    upload = page.get_by_role("button", name="Importar dados")
    upload.focus()
    page.keyboard.press("Enter")
    dialog = page.get_by_role("dialog")
    expect(dialog).to_be_visible()
    audit(page, "upload dialog")
    page.keyboard.press("Escape")
    expect(dialog).not_to_be_visible()
    expect(upload).to_be_focused()

    page.set_viewport_size({"width": 390, "height": 840})
    toggle = page.get_by_role("button", name="Menu", exact=True)
    expect(toggle).to_have_attribute("aria-expanded", "false")
    toggle.focus()
    page.keyboard.press("Enter")
    expect(page.get_by_role("link", name="DataLens", exact=True)).to_be_focused()
    expect(page.locator(".body")).to_have_attribute("inert", "")
    expect(page.get_by_role("button", name="Fechar menu")).to_be_visible()
    audit(page, "mobile navigation")
    page.keyboard.press("Escape")
    expect(toggle).to_be_focused()
    expect(toggle).to_have_attribute("aria-expanded", "false")

    page.keyboard.press("Enter")
    expect(page.get_by_role("link", name="DataLens", exact=True)).to_be_focused()
    page.keyboard.press("Tab")
    page.keyboard.press("Tab")
    expect(page.get_by_role("link", name="Dados", exact=True)).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", level=1, name="Dados")).to_be_focused()
    expect(toggle).to_have_attribute("aria-expanded", "false")
    page.get_by_role("button", name="Alternar tema").click()
    audit(page, "mobile dark theme")
    table = page.get_by_role("region", name="Prévia dos dados")
    table.focus()
    page.keyboard.press("ArrowRight")
    expect(table).to_be_focused()
    expect(table).not_to_have_js_property("scrollLeft", 0)

    browser.close()
    print("Keyboard navigation and ten Chromium axe checks passed")
