"""End-to-end replay of schema changes and original-key rules."""

import json
import os
import shutil

from playwright.sync_api import expect, sync_playwright


def check_schema():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page(viewport={"width": 1280, "height": 950})
        page.set_default_timeout(10000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on(
            "console",
            lambda msg: errors.append(msg.text[:300]) if msg.type == "error" else None,
        )
        page.goto(os.getenv("BASE_URL", "http://127.0.0.1:4200"))
        page.locator(".ring").wait_for()

        def button(label):
            page.get_by_role("button", name=label, exact=True).click()

        def link(label):
            page.get_by_role("link", name=label, exact=True).click()

        def select(label, value):
            page.get_by_role("combobox", name=label, exact=True).select_option(value)

        def commit(confirm="Aplicar alterações"):
            button(confirm)
            expect(page.locator("dialog")).not_to_be_visible()
            expect(page.locator("main [role=status]")).to_have_text(
                "Alterações aplicadas"
            )

        def exported():
            button("Exportar")
            with page.expect_download() as download:
                button("JSON")
            return json.loads(download.value.path().read_text())["result"]

        button("Importar dados")
        page.locator("input[type=file]").set_input_files(
            {
                "name": "itens.csv",
                "mimeType": "text/csv",
                "buffer": b"produto,lote,valor\nA,1,005\nA,2,15\nA,1,005\nB,,90\n",
            }
        )
        button("Analisar dados")
        expect(page.locator("dialog")).not_to_be_visible()
        link("Auditoria")
        select("Tipo", "key")
        select("Coluna", "produto")
        page.get_by_role("checkbox", name="lote").check()
        button("Adicionar regra · 0/12")
        expect(page.locator(".finding")).to_contain_text("Violações · 2 / 3")
        link("Limpeza")
        select("Operação", "rename")
        select("Coluna", "produto")
        page.get_by_label("Novo nome").fill("Artigo")
        button("Simular limpeza")
        commit()
        link("Auditoria")
        expect(page.locator(".finding")).to_contain_text("Artigo + lote")
        link("Limpeza")
        select("Operação", "convert")
        select("Coluna", "valor")
        select("Tipo de destino", "number")
        button("Simular limpeza")
        expect(page.locator(".changes tbody tr").first).to_contain_text("005")
        commit()
        select("Operação", "replace")
        page.get_by_label("Valor a localizar").fill("5")
        page.get_by_label("Novo valor").fill("25")
        button("Simular limpeza")
        commit()
        select("Operação", "removeColumn")
        select("Coluna", "lote")
        button("Simular limpeza")
        expect(page.locator("dialog")).to_contain_text("Regra suspensa")
        for width in (1280, 390, 320):
            page.set_viewport_size({"width": width, "height": 950})
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert page.locator("dialog").evaluate(
                "el=>el.scrollWidth<=el.clientWidth+1"
            )
            if width == 1280:
                page.screenshot(path="docs/schema-preview.png")
        button("Cancelar")
        assert exported()["headers"] == ["Artigo", "lote", "valor"]
        button("Simular limpeza")
        commit("Remover coluna")
        result = exported()
        assert result["rows"] == [["A", "25"], ["A", "15"], ["A", "25"], ["B", "90"]]
        assert not result["findings"][0]["active"]
        for _ in range(4):
            button("Desfazer")
            expect(page.locator("main .loading")).to_have_count(0)
        expect(page.get_by_text("Nenhuma alteração aplicada.")).to_be_visible()
        restored = exported()
        assert restored["headers"] == ["produto", "lote", "valor"]
        assert restored["rows"][0] == ["A", "1", "005"]
        assert restored["findings"][0]["ids"] == [0, 2]
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    check_schema()
