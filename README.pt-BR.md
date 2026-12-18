# DataLens — Intelligent Data Quality & Analytics Platform

**Ariane Rocha** · [English](README.md)

O DataLens identifica lacunas, repetições e inconsistências em tabelas. Você pode examinar os registros sinalizados e comparar a qualidade antes de confirmar uma limpeza.

![Painel com pedidos sintéticos](docs/dashboard-1440.png)

## Execução local

Com Docker e Compose, rode a demonstração na raiz do repositório e abra [localhost:4200](http://127.0.0.1:4200). A demonstração usa dados sintéticos e abre sem conta nem banco.

```sh
docker compose up --build
```

Para desenvolvimento sem Docker, use Linux, Python 3.12 com venv, Node.js 24, npm 11 e Make.

```sh
make install
make build
make serve
```

Para configurar certificados corporativos, consulte as [instruções de operação](docs/architecture.md). Após editar a interface, rode `make build`. Para testar o navegador, mantenha o servidor ligado e abra outro terminal.

```sh
# Pule o download se chromium já estiver no PATH.
.venv/bin/playwright install chromium
make e2e
```

## Experimente

1. Explore as vendas sintéticas ou importe CSV, uma planilha XLSX ou uma lista JSON de objetos planos. Confira a prévia e selecione **Analisar dados**.
2. Abra a auditoria e clique em uma contagem para ver as linhas afetadas. Consulte a [metodologia](docs/methodology.md) ou o ícone ao lado do score.
3. Simule a remoção de duplicados. Confira a comparação, aplique e desfaça. Também é possível remover linhas incompletas, preencher ausências com um valor manual, aparar espaços e alterar a capitalização.
4. Em **Anomalias**, compare IQR, Z-score e Isolation Forest para a coluna Valor. Investigue os casos destacados antes de tomar decisões.
5. Exporte CSV, XLSX com células de texto, JSON com auditoria e histórico ou o arquivo original. Use a impressão do navegador para salvar o relatório em PDF.

## Exploração e regras

Abra **Exploração**, marque **Focar entre os bigodes** e atualize a análise. Na amostra de vendas, o histograma passa a mostrar 1.201 de 1.202 medidas válidas. Use **Fora dos bigodes** para localizar o pedido de 35.000. Compare a média mensal ou importe uma tabela com duas medidas numéricas para explorar dispersão e correlação de Pearson. Os gráficos e as tabelas permitem acessar os registros correspondentes.

Em **Auditoria**, adicione um intervalo, categorias permitidas ou uma chave única. Compare violações antes e depois da limpeza. A imputação por média, mediana ou moda e a padronização de datas exigem simulação e confirmação. Consulte a [metodologia](docs/methodology.md) antes de interpretar valores imputados.

[Captura da exploração](docs/exploration.png) · [Relatório de exemplo](docs/sales-report.pdf)

## Transformações reversíveis

Em **Limpeza**, escolha **Renomear coluna**, **Remover coluna**, **Substituir valor exato** ou **Converter tipo**. Confira a amostra e o impacto sobre as regras antes de confirmar. Em **Auditoria**, selecione **Chave única** e marque até quatro colunas adicionais. As regras acompanham a coluna original após uma renomeação e ficam suspensas se uma coluna necessária for removida. Desfazer a remoção reativa a regra.

[Exemplo de remoção com regra suspensa](docs/schema-preview.png) · [Medições com 10.000 linhas](docs/performance.md)

Em Dados, busque em todas as colunas ou escolha uma e selecione 10, 25, 50 ou 100 linhas por página. A busca é literal e ignora maiúsculas e minúsculas. Cada consulta reenvia a fonte e reaplica as alterações confirmadas. Os filtros preservam os totais da auditoria e a exportação integral. A tabela de auditoria impressa inclui todas as colunas. Execute `.venv/bin/python tests/load_local.py` para medir a carga em um servidor local separado.

Angular 21, TypeScript estrito, SCSS e Plotly compartilham a origem com FastAPI, Pydantic, Pandas, NumPy, OpenPyXL e scikit-learn. O servidor processa as requisições sem reter um cadastro de arquivos. Atualizar a página limpa a análise aberta. Contas opcionais podem guardar resumos privados.

Os limites padrão são 2 MB, 10.000 linhas, 80 colunas, 200.000 células com cabeçalhos e 25 operações. CSV exige ao menos duas colunas. Use dados sem informações sensíveis. A validação desta versão cobre o ambiente local.

[Captura móvel](docs/dashboard-390.png) · [Arquitetura e API](docs/architecture.md) · [Segurança](SECURITY.md) · [Dependências](docs/dependencies.md) · [Roadmap](ROADMAP.md) · [Validação](PROJECT_STATUS.md)

## Contas opcionais

Consulte [configuração e testes de contas](docs/accounts.md) para habilitar cadastro, login, edição de perfil, troca de senha e exclusão com PostgreSQL. O modo padrão continua sem banco de dados. O login protege a conta. O processamento de arquivos continua público e volátil. Em Histórico, uma conta pode salvar, comparar e excluir resumos privados.
