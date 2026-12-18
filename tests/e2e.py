import os
import shutil

from playwright.sync_api import sync_playwright

url = os.getenv("BASE_URL", "http://127.0.0.1:4200")
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(viewport={"width": 1440, "height": 940})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on(
        "console",
        lambda msg: errors.append(msg.text[:300]) if msg.type == "error" else None,
    )
    page.goto(url)
    page.set_default_timeout(8000)
    page.locator(".ring").wait_for()
    page.wait_for_selector(".barlayer")
    page.evaluate("document.fonts.ready")
    for width in (1440, 1024, 768, 390, 320):
        page.set_viewport_size({"width": width, "height": 940})
        page.wait_for_timeout(350)
        if width in (1440, 390):
            page.screenshot(path=f"docs/dashboard-{width}.png")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({"width": 1280, "height": 800})

    def click(name):
        page.get_by_role("button", name=name, exact=True).click()

    def link(name):
        page.get_by_role("link", name=name, exact=True).click()

    def upload(name, content):
        click("Importar dados")
        page.locator("input[type=file]").set_input_files(
            {"name": name, "mimeType": "application/octet-stream", "buffer": content}
        )

    link("Exploração")
    page.locator("dl-exploration .barlayer").wait_for()
    page.get_by_text("Média mensal", exact=False).first.wait_for()
    page.get_by_role("checkbox", name="Focar entre os bigodes").check()
    page.get_by_label("Intervalos", exact=True).fill("10")
    click("Atualizar análise")
    page.get_by_text("1201 / 1202", exact=True).wait_for()
    page.wait_for_selector("dl-plot .barlayer .point")
    page.wait_for_timeout(350)
    page.screenshot(path="docs/exploration.png", full_page=True)
    for width in (1024, 768, 390, 320):
        page.set_viewport_size({"width": width, "height": 940})
        page.wait_for_timeout(220)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({"width": 1280, "height": 800})
    click("Fora dos bigodes · 1")
    page.get_by_text("PED-10101", exact=True).wait_for()
    link("Auditoria")
    page.get_by_label("Mínimo", exact=True).fill("0")
    page.get_by_label("Máximo", exact=True).fill("900")
    click("Adicionar regra · 0/12")
    page.locator(".finding").wait_for()
    click("Exportar")
    with page.expect_download() as exported:
        click("JSON")
    import json

    report = json.loads(exported.value.path().read_text())
    assert report["exploration"]["outliers"] == [100]
    assert 100 in report["result"]["findings"][0]["ids"]
    link("Limpeza")
    page.get_by_label("Operação").select_option("medianFill")
    page.get_by_role("combobox", name="Coluna").select_option("Valor")
    click("Simular limpeza")
    page.get_by_text("Violações", exact=False).first.wait_for()
    click("Aplicar alterações")
    page.locator("main").get_by_text("Alterações aplicadas").wait_for()
    click("Desfazer")
    page.get_by_text("Nenhuma alteração aplicada.").wait_for()
    link("Auditoria")
    click("Remover")
    page.locator(".finding").wait_for(state="detached")
    upload("correlation.csv", b"x,y,label\n1,6,A\n2,4,B\n3,2,C\n")
    click("Analisar dados")
    page.locator("dialog").wait_for(state="hidden")
    link("Exploração")
    page.get_by_text("Pearson r = -1", exact=False).wait_for()
    assert page.locator(".matrix td").count() == 4
    link("Visão geral")
    click("Importar dados")
    click("Abrir demonstração →")
    page.locator("dialog").wait_for(state="hidden")
    link("Anomalias")
    click("Comparar métodos")
    page.get_by_text("35.000", exact=True).wait_for(timeout=15000)
    link("Auditoria")
    click("Duplicados · 50 →")
    page.get_by_text("1 – 10 de 50").wait_for()
    link("Visão geral")
    upload("t.csv", b"id,email\n1,a@b.com\n1,a@b.com\n2,\n")
    page.get_by_text("3 registros", exact=False).wait_for()
    click("Analisar dados")
    page.locator("dialog").wait_for(state="hidden")
    link("Limpeza")
    click("Simular limpeza")
    click("Aplicar alterações")
    click("Exportar")
    with page.expect_download() as download:
        click("CSV")
    assert (
        download.value.path().read_text(encoding="utf-8-sig")
        == "id,email\n1,a@b.com\n2,\n"
    )
    click("Desfazer")
    page.get_by_text("Nenhuma alteração aplicada.").wait_for()
    link("Relatórios")
    page.wait_for_selector(".barlayer")
    assert page.pdf().startswith(b"%PDF")
    upload("list.json", b'[{"name":"<script>","id":"001"}]')
    click("Analisar dados")
    page.locator("main").get_by_text("<script>").wait_for()
    from io import BytesIO

    import openpyxl

    book = openpyxl.Workbook()
    for tab in (book.active, book.create_sheet("Sheet2")):
        tab.append(["column"])
        tab.append([tab.title])
    buffer = BytesIO()
    book.save(buffer)
    upload("book.xlsx", buffer.getvalue())
    page.locator("dialog select").select_option("Sheet2")
    page.locator("dialog td").get_by_text("Sheet2").wait_for()
    click("Analisar dados")
    page.locator("main td").get_by_text("Sheet2").wait_for()
    click("Alternar tema")
    click("PT-BR")
    page.get_by_role("heading", name="Overview").wait_for()
    assert not errors, errors
    browser.close()
