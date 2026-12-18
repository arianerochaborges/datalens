"""Check paging, off-page previews, full export and wide print output."""

import json
import os
import shutil
import subprocess

from playwright.sync_api import expect, sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.set_default_timeout(10000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(os.getenv("BASE_URL", "http://127.0.0.1:4200"))
    page.locator(".ring").wait_for()

    def click(label, role="button"):
        page.get_by_role(role, name=label, exact=True).click()

    headers = [f"field_{i:02}" for i in range(80)]
    headers[40] += "x" * 75 + "endMarker"
    records = [[f"v{i}_{j}" for j in range(80)] for i in range(31)]
    records[28][0] = "Needle"
    records[4][1] = "Needle"
    records[9][79] = ""
    content = "\n".join(",".join(row) for row in [headers, *records])
    click("Importar dados")
    page.locator("input[type=file]").set_input_files(
        dict(name="wide.csv", mimeType="text/csv", buffer=content.encode())
    )
    with page.expect_response("**/api/v1/analyze") as response:
        click("Analisar dados")
    assert len(response.value.json()["rows"]) == 10
    expect(page.locator("dialog")).not_to_be_visible()
    click("Dados", "link")
    page.get_by_label("Linhas por página").wait_for()
    click("Próxima")
    expect(page.get_by_text("11 – 20 de 31")).to_be_visible()
    page.get_by_label("Linhas por página").select_option(label="25")
    expect(page.get_by_text("1 – 25 de 31")).to_be_visible()
    page.get_by_label("Buscar nos dados").fill("needle")
    expect(page.get_by_text("1 – 2 de 2")).to_be_visible()
    page.get_by_label("Coluna de busca").select_option("field_00")
    expect(page.get_by_text("1 – 1 de 1")).to_be_visible()
    expect(page.locator("main tbody td").first).to_have_text("29")
    page.set_viewport_size({"width": 320, "height": 850})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.set_viewport_size({"width": 1280, "height": 900})
    click("Limpeza", "link")
    page.get_by_role("combobox", name="Operação", exact=True).select_option("replace")
    page.get_by_label("Valor a localizar").fill("Needle")
    page.get_by_label("Novo valor").fill("Edited")
    click("Simular limpeza")
    expect(page.locator(".changes tbody tr").first).to_contain_text("Needle")
    click("Aplicar alterações")
    expect(page.locator("dialog")).not_to_be_visible()
    click("Exportar")
    with page.expect_download() as download:
        click("JSON")
    result = json.loads(download.value.path().read_text())["result"]
    assert len(result["rows"]) == 31 and result["rows"][28][0] == "Edited"
    click("Relatórios", "link")
    expect(page.locator(".audit tbody tr")).to_have_count(80)
    page.evaluate("document.fonts.ready")
    pdf = page.pdf(format="A4", print_background=True, path=os.getenv("WIDE_PDF"))
    assert pdf.startswith(b"%PDF")
    if shutil.which("pdftotext"):
        contents = subprocess.check_output(
            ["pdftotext", "-raw", "-", "-"], input=pdf
        ).decode()
        compact = "".join(contents.split())
        assert all(name in compact for name in headers), [
            h for h in headers if h not in compact
        ]
    assert not errors, errors
    browser.close()
    print("Pagination, filters, full export and wide report passed")
