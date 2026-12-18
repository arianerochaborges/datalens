# Metodologia v1

O resultado descreve a estrutura observada. Um conjunto completo com dados factualmente errados pode obter 100. Examine os registros e confirme o significado das colunas antes de tratar.

| Dimensão | Cálculo |
|---|---|
| Completude | Células com conteúdo após retirar espaços externos / total de células |
| Unicidade | Linhas distintas / linhas totais, considerando todas as colunas como importadas na versão |
| Consistência | Células preenchidas sem espaços externos / células preenchidas |
| Validade | Valores preenchidos aceitos pelas regras de número, data ou e-mail / valores preenchidos nessas colunas |

Multiplicamos a média aritmética das razões aplicáveis por 100. Denominadores zero excluem a dimensão e redistribuem os pesos igualmente. Arredondamos a uma casa decimal após calcular a média, usando ponto flutuante e arredondamento ao par em empates exatos. As faixas de apresentação são heurísticas, excelente a partir de 90, bom a partir de 75 e atenção abaixo disso. O score pode cair após a limpeza porque denominadores e tipos são reavaliados.

## Perfil e interpretação

- Nomes de identificadores conhecidos ou inteiros com zeros iniciais evitam estatísticas quantitativas. E-mails usam teste sintático simples. Detectamos booleanos por vocabulário. Números exigem ao menos 80% dos valores preenchidos conversíveis, finitos e de magnitude até 10¹⁰⁰. Vírgula decimal é aceita, agrupamento de milhares é ambíguo. Datas usam nome data/date ou 80% de prefixos reconhecidos e validação de calendário ISO, ISO com hora ou dia/mês/ano. Outras colunas são categóricas até o maior entre dois e 20% dos preenchidos distintos, ou texto. Inferência pode falhar, inclusive em códigos numéricos.
- Frequências e cardinalidade ignoram espaços externos e ausências. O perfil mostra os cinco valores mais frequentes. Estatísticas usam valores numéricos elegíveis, desvio padrão populacional e quartis por interpolação linear. Duplicação exata mantém a primeira ocorrência. Espaços contam como recomendação, formatos incompatíveis como suspeita. Problemas podem se sobrepor. Recomendações locais seguem regras por contagem.
- Transformações seguem a ordem confirmada. Remover incompletos elimina linhas com qualquer ausência. Preenchimento substitui células em branco da coluna selecionada por um literal. A simulação apresenta contagens e uma amostra. O histórico identifica todas as linhas alteradas por posição original. Desfazer reexecuta o prefixo anterior. Não há imputação automática.

## Anomalias univariadas

Exigimos 20 números elegíveis e variação. É um limite operacional. Não garante poder estatístico. Excluímos ausentes e inválidos, sem imputar. IQR sinaliza fora de [Q1 − k IQR, Q3 + k IQR], com k inicial 1,5. Se o intervalo interquartil for zero, o método fica indisponível. Z = (x − média) / desvio padrão populacional. O padrão sinaliza |Z| > 3. Avalie simetria e caudas antes de interpretar. Valores extremos podem afetar a própria referência.

Isolation Forest ajusta 100 árvores com semente 42 na coluna padronizada e inverte decision_function. Pontuações positivas indicam isolamento acima do limiar ajustado pela contaminação, inicialmente 1%. Essa fração é uma hipótese do operador e empates podem alterar a proporção observada. A tabela exibe a união dos sinais, inclusive divergências. Nenhum sinal prova fraude, altera o score ou exclui linhas. Não há validação preditiva fora da amostra.

## Exploração por versão

A exploração usa os valores numéricos elegíveis da coluna na versão atual. O total excluído abrange ausências e incompatibilidades. Quantis de 5%, 25%, 50%, 75% e 95% usam interpolação linear. A variância é populacional, com divisor n. A amplitude é máximo menos mínimo. A moda numérica só aparece quando há uma única frequência máxima com repetição. Uma única observação tem variância descritiva zero. A interface sinaliza amostras com menos de 20 observações para revisão. Esse corte não é um teste estatístico.

- O histograma usa de 2 a 50 intervalos de mesma largura entre os extremos selecionados. Os limites inferiores são inclusivos. Apenas o último inclui o limite superior. Para valores constantes há uma única barra. Aritmética de ponto flutuante pode fundir limites adjacentes muito próximos. As porcentagens usam apenas observações exibidas e são arredondadas separadamente. Consulte o JSON para limites sem arredondamento de apresentação.
- A caixa representa Q1, mediana e Q3. Os bigodes alcançam o primeiro e último valores observados dentro das cercas de Tukey de 1,5 × IQR. Valores externos aparecem como contagem com acesso às linhas de origem. O foco entre bigodes restringe somente o histograma. Se IQR = 0, a caixa representa o valor comum dos quartis e os demais pontos ficam fora da caixa. O detector de anomalias desativa sua regra de IQR nessa situação.
- O diagrama de dispersão e a correlação de Pearson usam observações finitas pareadas. A matriz apresenta o par escolhido e até oito outras medidas na ordem do arquivo. Cada célula usa seu próprio conjunto de pares válidos e mostra n. Com menos de três pares ou variância zero em qualquer vetor, r fica indisponível. A cor resume o sinal e a magnitude, com o coeficiente escrito na célula. Amostras diferentes por célula limitam comparações. Correlação linear não estabelece causalidade.
- A média mensal é a média aritmética das medidas com datas válidas no mês indicado, sem completar lacunas de calendário. Meses sem observações não aparecem. Linhas repetidas participam de todos os cálculos até que a deduplicação seja confirmada.
- A interface mostra o último cálculo solicitado. Alterar os controles exige clicar em Atualizar análise. Aplicar ou desfazer uma transformação invalida gráficos exploratórios e anomalias anteriores.

## Regras, prioridades e limpeza

Até 12 regras por arquivo podem ser aplicadas em Auditoria. Os testes ignoram vazios e retiram espaços externos apenas durante a comparação. Um intervalo fechado inclui ambos os limites e sinaliza também valores não numéricos. Categorias são literais sensíveis a maiúsculas, até 50 itens, separados por barra vertical na interface. Chave única destaca todas as ocorrências repetidas de uma coluna. A deduplicação padrão considera a linha inteira e preserva a primeira ocorrência.

As regras são independentes do score v1. Cada resultado fornece total avaliado e linhas sinalizadas. O provedor local ordena restrições explícitas em P1, ausências, formatos suspeitos e duplicidades em P2, e espaços em P3. Dentro de cada grupo, prioriza o maior número de linhas afetadas e mostra até cinco recomendações. Uma linha pode aparecer em várias regras. Essa ordem operacional não estima impacto financeiro ou probabilidade de erro.

Ao solicitar imputação, média e mediana consideram ao menos dois números válidos na versão atual. A moda de texto, categoria ou booleano exige um único literal mais frequente com repetição. Empates impedem a operação. Apenas ausências são preenchidas. A prévia e o histórico mostram o valor de substituição. A imputação pode reduzir artificialmente a variabilidade, deslocar distribuições e distorcer correlações. A normalização de datas converte datas válidas para ano-mês-dia e mantém hora quando presente. Formatos desconhecidos permanecem intactos.

## Mudanças de esquema e validação de chaves

- Uma chave contém de uma a cinco colunas distintas. A análise exclui as linhas que tenham ao menos um componente vazio. Sem concatenar os campos, compara tuplas após retirar espaços das extremidades. A verificação diferencia maiúsculas e minúsculas. Todas as ocorrências de uma combinação repetida entram na contagem. Não há exclusão automática. A remoção de duplicados continua comparando linhas completas.
- Renomear exige um nome único e imprimível de até 100 caracteres, sem espaços externos. A remoção da última coluna é bloqueada. A prévia compara o efeito das alterações sobre o score e as regras. Remover uma coluna pode aumentar o score apenas por mudar os denominadores. Uma regra suspensa não comprova que um problema foi resolvido.
- A substituição literal compara a célula inteira, inclusive espaços, sem expressões regulares. Uma substituição vazia limpa as células correspondentes. Para preencher vazios, escolha o tratamento de ausências. As colunas com tipo explícito continuam sujeitas a validação após as operações.
- São aceitos os tipos texto, número, booleano e data. As células em branco são mantidas. A conversão falha por inteiro se encontrar um valor preenchido incompatível. Texto conserva a representação atual. Número admite sinal, ponto ou vírgula decimal e expoente, sem agrupamento de milhares. A normalização usa Decimal e limita magnitudes não nulas a 10⁻¹⁰⁰ até 10¹⁰⁰. As análises seguintes usam ponto flutuante de 64 bits, sujeito a arredondamento. Evite converter identificadores.
- Booleanos aceitam true/false, sim/não, yes/no e 1/0 sem distinguir caixa e são gravados como true/false. Datas aceitam ano-mês-dia, dia/mês/ano e ano-mês-dia com hora, minuto e segundo. A conversão exige datas possíveis. Já a operação de padronizar datas preserva valores desconhecidos.
- O histórico de operações de esquema identifica as linhas abrangidas pela mudança de coluna ou tipo, inclusive quando a grafia do valor permaneceu igual. Nas operações de conteúdo, lista as linhas efetivamente alteradas. O CSV e o XLSX de saída preservam as proteções contra fórmulas. Tipos explícitos e vínculos de regras são registrados no JSON da sessão.

## Comparação reproduzível dos detectores

Execute `.venv/bin/pytest -q tests/test_detector_reference.py`. A amostra contém −80, os inteiros de 0 a 37, 65 e 160. Com fator 1,5 os limites do IQR são −21 e 59. Com limiar 3 o Z-score sinaliza somente −80 e 160. O Isolation Forest com semente 42, 100 árvores e contaminação 0,1 sinaliza −80, 0, 65 e 160. O teste usa statistics da biblioteca padrão como referência independente para quartis inclusivos e desvio populacional. Os escores da floresta são uma referência de regressão da versão fixada. A seleção de 0 ilustra como um extremo local pode ser sinalizado mesmo dentro dos limites dos outros métodos. A comparação não mede precisão em dados reais.
