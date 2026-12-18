"""Exercise a synthetic account on a dedicated loopback test server."""

import os
import secrets
import shutil
import uuid

from playwright.sync_api import expect, sync_playwright

base_url = os.getenv("BASE_URL", "http://127.0.0.1:4211")
certificate_pin = os.getenv("DATALENS_TEST_TLS_PIN")
launch_args = (
    [f"--ignore-certificate-errors-spki-list={certificate_pin}"]
    if certificate_pin
    else []
)

with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=shutil.which("chromium"), args=launch_args
    )
    context = browser.new_context()
    page = context.new_page()
    page.set_default_timeout(15000)
    expect.set_options(timeout=15000)
    errors = []
    api_failures = []

    def record_response(response):
        path = response.url.removeprefix(base_url).split("?", 1)[0]
        if path.startswith("/api/v1/") and response.status >= 400:
            api_failures.append((response.status, path))

    def ensure_demo(tab):
        current_file = tab.locator(".filename")
        retry = tab.get_by_role("button", name="Abrir demonstração", exact=True)
        expect(current_file.or_(retry)).to_be_visible()
        if retry.is_visible():
            retry.click()
        expect(current_file).to_be_visible()

    page.on("response", record_response)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(base_url)
    ensure_demo(page)
    account = page.locator("dl-account")
    dialog = account.locator("dialog")
    email = f"test-{uuid.uuid4().hex}@example.org"
    password = secrets.token_urlsafe(18)

    def click(name):
        account.get_by_role("button", name=name, exact=True).click()

    def submit(name):
        with page.expect_navigation():
            click(name)
        expect(account.locator("button.trigger")).to_be_visible()

    other = page.context.new_page()
    other.on("response", record_response)
    other.on("pageerror", lambda error: errors.append(str(error)))
    other.goto(base_url)
    ensure_demo(other)
    secondary = other.locator("dl-account .trigger")
    expect(secondary).to_have_text("Entrar")
    click("Entrar")
    click("Criar conta")
    dialog.get_by_label("Nome de exibição").fill("Alice")
    dialog.get_by_label("E-mail").fill(email)
    dialog.get_by_label("Senha", exact=True).fill(password)
    submit("Criar conta")
    expect(account.locator(".trigger")).to_have_text("Alice")
    expect(secondary).to_have_text("Alice")
    if base_url.startswith("https://"):
        cookie = next(
            cookie
            for cookie in context.cookies(base_url)
            if cookie["name"] == "__Host-datalens"
        )
        assert cookie["secure"] and cookie["httpOnly"]
        assert cookie["sameSite"] == "Lax" and cookie["path"] == "/"

    click("Minha conta")
    dialog.get_by_label("Nome de exibição").fill("Alice Test")
    click("Salvar nome")
    expect(dialog).not_to_be_visible()
    expect(account.locator(".trigger")).to_have_text("Alice Test")
    ensure_demo(page)
    page.get_by_role("link", name="Histórico", exact=True).click()
    history = page.locator("dl-summaries")
    save = history.get_by_role("button", name="Salvar resumo")
    expect(save).to_be_disabled()
    expect(history.get_by_text("Nenhum resumo salvo.")).to_be_visible()
    history.get_by_label("Prazo em dias").select_option("7")
    history.get_by_role("checkbox").check()
    save.click()
    expect(history.get_by_text("Resumo salvo.")).to_be_visible()
    expect(save).to_be_disabled()
    history.get_by_role("checkbox").check()
    save.click()
    expect(history.locator(".choices select").first.locator("option")).to_have_count(2)
    history.locator(".choices select").last.select_option(index=1)
    assert history.locator("thead th").last.inner_text() != "Atual"
    page.set_viewport_size({"width": 320, "height": 860})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({"width": 1280, "height": 900})
    click("Minha conta")
    expect(secondary).to_have_text("Alice Test")
    click("Sair")
    submit("Sair")
    expect(secondary).to_have_text("Entrar")
    ensure_demo(page)
    ensure_demo(other)
    click("Entrar")
    dialog.get_by_label("E-mail").fill(email)
    dialog.get_by_label("Senha", exact=True).fill(password)
    dialog.locator("button[type=submit]").click()
    expect(account.locator(".trigger")).to_have_text("Alice Test")
    ensure_demo(page)
    expect(
        history.locator(".choices select").first.locator("option"),
        f"Saved summaries should return after login. API failures: {api_failures}",
    ).to_have_count(2)
    history.get_by_role("button", name="Excluir resumo").click()
    history.get_by_role("button", name="Confirmar exclusão").click()
    expect(history.locator(".choices select").first.locator("option")).to_have_count(1)
    click("Minha conta")
    expect(secondary).to_have_text("Alice Test")
    click("Excluir conta")
    dialog.get_by_label("Senha", exact=True).fill(password)
    submit("Excluir conta")
    expect(account.locator(".trigger")).to_have_text("Entrar")
    expect(secondary).to_have_text("Entrar")
    assert not errors, errors
    browser.close()
    print("Synthetic account lifecycle passed")
