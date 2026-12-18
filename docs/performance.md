# Desempenho local · 17/12/2026

Medições no ambiente Linux de desenvolvimento com Python 3.12, um servidor Uvicorn local e um processo novo por requisição. O CSV sintético ocupa 739.261 bytes e contém 10.000 registros, 19 colunas numéricas e 190.019 células incluindo o cabeçalho. Os valores se repetem em ciclos de 1.000 registros. A auditoria verifica a presença de 9.000 duplicatas após as primeiras ocorrências.

| Fluxo | Antes, ms | Depois, ms | Mediana antes → depois |
|---|---|---|---|
| Importação e prévia de 10 linhas | 723, 467, 463 | 473, 341, 365 | 467 → 365 ms |
| Importação e auditoria completa | 902, 754, 758 | 685, 729, 818 | 758 → 729 ms |
| Exploração com dispersão e matriz 10 × 10 | 706, 678, 703 | 592, 535, 536 | 703 → 536 ms |
| Quatro transformações, regra e auditoria | indisponível | 733, 820, 731 | 733 ms |

O último fluxo renomeia uma coluna, converte seus valores em números, substitui dez ocorrências, remove outra coluna e verifica a unicidade de uma chave de duas colunas. Uma execução separada do processo de análise registrou pico de memória residente de **91,9 MiB** com a mesma entrada. Esse pico exclui o processo HTTP, o navegador e outras requisições.

## Como reproduzir

Com o servidor local na porta 4200, execute na raiz do projeto.

```sh
.venv/bin/python tests/benchmark_limits.py
.venv/bin/python tests/benchmark_transform.py
```

Os três primeiros fluxos foram medidos antes e depois das mudanças no processamento. A validação de caracteres de controle passou a examinar o CSV de uma só vez. Os limites de tamanho de campo e largura da tabela continuam sendo verificados por linha. O carregamento de OpenPyXL ficou restrito a operações Excel. O cálculo de Pearson usa máscaras numéricas e calcula cada par uma vez, mantendo o tratamento individual de ausências. A prévia converte somente as primeiras dez linhas para listas.

São três requisições sequenciais por fluxo, incluindo preparação do corpo HTTP, transporte local e resposta. O tempo de desenho da interface fica de fora. Os testes não controlaram outras tarefas da máquina. A pequena amostra permite verificar funcionamento perto dos limites de linhas e células, sem estimar capacidade em produção, percentis, latência sob carga ou o custo de outros formatos.

## Carga local com duas solicitações simultâneas

Em 17/12/2026, `.venv/bin/python tests/load_local.py` iniciou um processo Uvicorn separado em loopback. O arquivo sintético de tests/benchmark_limits.py contém 10.000 linhas e 19 colunas. A resposta de auditoria passou de 1.449.100 para 62.245 bytes com `compact: true` no mesmo arquivo, uma redução de 95,7% no corpo da resposta. O arquivo enviado continuou idêntico.

Foram 36 pares de requisições com início programado a cada 2,5 segundos. Cada par combina uma busca exata de trecho na primeira coluna com uma página final ou uma auditoria compacta. O script confere IDs, totais e códigos HTTP. Todas as 72 solicitações passaram em 87,9 segundos, descontando as duas medições de tamanho iniciais.

| Operação | Requisições | Mediana (ms) | P95 (ms) | Máximo (ms) |
|---|---:|---:|---:|---:|
| Busca por 999 | 36 | 422 | 1.062 | 1.171 |
| Última página | 24 | 428 | 1.059 | 1.106 |
| Auditoria compacta | 12 | 697 | 1.479 | 1.479 |

O P95 usa a posição arredondada para cima. Com 12 auditorias ele coincide com o máximo. O tempo inclui o transporte local e a leitura do corpo HTTP. O teste compartilhou a máquina com tarefas de desenvolvimento, incluindo compilação. O cenário não mede saturação, uso prolongado por horas, latência de rede externa ou concorrência entre clientes reais. Os limites de admissão permanecem ativos.
