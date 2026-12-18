# Demonstração do DataLens no GitHub Pages

A página usa a auditoria e a remoção de duplicatas do DataLens aplicadas ao CSV sintético de vendas. Os resultados são gerados no desenvolvimento e distribuídos como JSON. A interface funciona em um servidor estático. Filtrar, buscar, paginar, simular e desfazer acontecem no navegador.

## Gerar e abrir localmente

Na raiz do repositório, com as dependências Python instaladas:

```sh
PYTHONPATH=. .venv/bin/python sample-data/generate_portfolio_demo.py
python3 -m http.server 4227 --bind 127.0.0.1 --directory docs
```

Abra <http://127.0.0.1:4227/demo/>.

## Publicação

Mantenha `docs/index.html` e `docs/demo/` no repositório. Em **Settings → Pages**, escolha **Deploy from a branch**, selecione a branch `main` e a pasta `/docs`. Depois que a publicação terminar, o endereço esperado do projeto é <https://arianerochaborges.github.io/datalens/demo/>.

No portfólio, use esse endereço no botão **Experimentar o DataLens**. O repositório continua com as instruções para executar o aplicativo completo.
