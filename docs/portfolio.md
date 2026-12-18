# DataLens · Ariane Rocha

Aplicação full stack para investigar problemas de qualidade, comparar tratamentos reversíveis e identificar observações raras. Reúne Angular, FastAPI e processamento científico em Python. A arquitetura sem estado permite testar arquivos sem criar uma conta. A contrapartida é o reprocessamento por operação e a ausência de histórico após atualizar a página.

## Roteiro de avaliação

1. Abra o painel de pedidos sintéticos. Veja o [desktop](dashboard-1440.png) e o [celular](dashboard-390.png).
2. A auditoria da amostra de 1.250 registros e oito colunas encontrou 187 ausências, 76 células com espaços externos, 57 valores incompatíveis e 50 repetições exatas. O score de 97,9 ilustra por que a análise por coluna continua importante mesmo com média alta.
3. Em Limpeza, simule deduplicar. A versão proposta contém 1.200 registros. Aplique e desfaça.
4. Em Anomalias, compare os métodos padrão sobre Valor. Foram avaliados 1.202 números e excluídos 48 valores não elegíveis. A união dos métodos sinalizou 13 registros para revisão. O pedido PED-10101 contém o valor sintético 35.000.

## Medição local em 17/12/2026

Rodamos `.venv/bin/python tests/benchmark.py` contra a instância Linux local sem Docker e sem concorrência intencional. O tempo de cada POST inclui envio local, criação do processo, cálculos e recebimento da resposta. Não inclui desenho no navegador. Arquivo de 109.693 bytes.

| Operação | Três medições em ms | Mediana |
|---|---|---|
| Auditoria | 433, 699, 363 | 433 ms |
| Comparação univariada | 1293, 1597, 1490 | 1490 ms |

A amostra pequena serve para reproduzir uma experiência local. Não estima capacidade de produção, percentis de latência ou desempenho sob carga. A integração com arirbs.github.io permanece futura.
