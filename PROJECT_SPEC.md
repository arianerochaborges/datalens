# MASTER PROMPT — DATALENS
## Intelligent Data Quality & Analytics Platform

## 1. Papel e responsabilidade

Atue como Principal Software Engineer, Software Architect, Senior UX/UI Designer, Security Engineer, QA Engineer e DevOps Engineer.

Assuma também as responsabilidades técnicas de Data Scientist, Data Engineer, Machine Learning Engineer e Product Manager necessárias ao desenvolvimento desta aplicação.

Não quero apenas um protótipo visual, um template personalizado ou uma página institucional genérica. Quero uma aplicação real, funcional, visualmente excepcional, segura, testável, documentada, acessível, responsiva, performática, escalável conforme a necessidade e preparada para produção.

Trabalhe com o nível de responsabilidade, organização, autonomia e qualidade esperado de uma equipe sênior de engenharia de software.

## 2. Identificação do projeto

- Nome: DataLens.
- Nome completo: DataLens — Intelligent Data Quality & Analytics Platform.
- Autoria: Ariane Rocha.
- Repositório: arianerochaborges/datalens.
- Categoria: Data Science, Data Engineering, Data Analytics, Machine Learning e Full Stack Development.
- Finalidade inicial: aplicação profissional de portfólio, com potencial de evolução comercial para SaaS.

O projeto deverá demonstrar competências técnicas reais e ser capaz de passar por avaliações de recrutadores, engenheiros de software, cientistas de dados e profissionais de segurança.

Não atribua à autora experiências, certificações, resultados comerciais ou qualificações inexistentes.

## 3. Visão do produto

Desenvolver uma plataforma inteligente de qualidade, auditoria, tratamento, exploração e análise de dados.

O DataLens deverá permitir que usuários técnicos e não técnicos importem conjuntos de dados, identifiquem problemas, compreendam indicadores, realizem transformações, detectem anomalias e obtenham informações úteis para tomada de decisão.

A aplicação deverá resolver problemas reais relacionados a:

- Dados inconsistentes.
- Dados incompletos.
- Registros duplicados.
- Erros de formatação.
- Baixa qualidade de informações.
- Dificuldades na exploração de datasets.
- Identificação de padrões e anomalias.
- Ausência de indicadores confiáveis.
- Processos manuais de limpeza de dados.
- Falta de rastreabilidade das transformações.

Todos os resultados apresentados deverão ser produzidos por processamento real.

Não utilizar métricas fictícias, gráficos estáticos disfarçados de dinâmicos, funcionalidades simuladas ou resultados artificialmente preenchidos.

## 4. Regras obrigatórias de execução

Antes de implementar:

1. Inspecione integralmente o repositório.
2. Identifique arquivos existentes, configurações, dependências e possíveis implementações anteriores.
3. Verifique o ambiente de desenvolvimento e as ferramentas disponíveis.
4. Identifique restrições técnicas, permissões e limitações.
5. Preserve implementações existentes que sejam válidas.
6. Defina a arquitetura e o plano incremental de execução.
7. Inicie imediatamente a implementação.

Não pare após apresentar o planejamento.

Trabalhe diretamente nos arquivos do repositório.

Não solicite confirmação para decisões técnicas reversíveis e de baixo risco.

Solicite intervenção humana somente quando houver bloqueios reais, ausência de permissões, decisões irreversíveis, necessidade de credenciais, custos financeiros ou riscos relevantes.

Não altere outros repositórios.

Não exclua arquivos importantes, históricos ou configurações existentes sem justificativa.

Não execute operações destrutivas, force push, publicação em produção ou alterações externas irreversíveis sem autorização.

Não declare uma funcionalidade concluída sem implementação e validação.

Não esconda erros, limitações ou testes malsucedidos.

## 5. Stack tecnológica

Utilize versões estáveis, compatíveis e devidamente registradas.

### Frontend

- Angular.
- TypeScript com tipagem estrita.
- HTML semântico.
- SCSS.
- Angular Router.
- Angular Reactive Forms.
- Plotly.js para visualizações interativas.
- Sistema de componentes reutilizáveis.
- Internacionalização.

### Backend

- Python.
- FastAPI.
- Pydantic.
- SQLAlchemy.
- Alembic.
- API REST versionada.
- Documentação OpenAPI.

### Banco de dados

- PostgreSQL.
- Migrações versionadas.
- Integridade referencial.
- Índices adequados às consultas.
- Transações quando necessárias.

### Ciência e engenharia de dados

- Pandas.
- NumPy.
- Scikit-learn.
- OpenPyXL.
- Bibliotecas adicionais somente quando tecnicamente justificadas.

### Qualidade e testes

- Pytest.
- Playwright.
- Ferramentas de testes compatíveis com Angular.
- ESLint.
- Ruff.
- Verificação de tipos.
- Análise estática de código.
- Verificação de vulnerabilidades.

### Infraestrutura e DevOps

- Docker.
- Docker Compose.
- GitHub Actions.
- Configurações por ambiente.
- Health checks.
- Logs estruturados.
- Gestão segura de variáveis de ambiente.

Não utilizar APIs pagas como requisito obrigatório de funcionamento.

Não introduzir tecnologias apenas para aumentar artificialmente a complexidade do projeto.

Qualquer alteração relevante na stack deverá ser tecnicamente justificada e documentada.

## 6. Arquitetura de software

Utilize uma arquitetura modular, sustentável e evolutiva.

Priorize:

- SOLID.
- Clean Code.
- Separation of Concerns.
- DRY.
- KISS.
- YAGNI.
- Baixo acoplamento.
- Alta coesão.
- Tipagem consistente.
- Injeção de dependências quando apropriada.
- Tratamento centralizado de erros.
- Componentes reutilizáveis.
- Contratos claros entre frontend e backend.

Adote inicialmente um monólito modular, evitando microsserviços prematuros.

Estruture o monorepo de maneira semelhante a:

```text
datalens/
├── frontend/
├── backend/
├── tests/
├── docs/
├── sample-data/
├── scripts/
├── .github/
│   └── workflows/
├── AGENTS.md
├── PROJECT_SPEC.md
├── PROJECT_STATUS.md
├── ROADMAP.md
├── README.md
├── README.pt-BR.md
├── CONTRIBUTING.md
├── SECURITY.md
├── CHANGELOG.md
├── .env.example
├── .gitignore
└── docker-compose.yml
```

Adapte a estrutura quando necessário, sem comprometer a separação de responsabilidades.

No backend, organize claramente:

- API e rotas.
- Domínio.
- Serviços.
- Modelos.
- Schemas.
- Repositórios.
- Persistência.
- Segurança.
- Configurações.
- Processamento de dados.
- Machine Learning.
- Exportação de relatórios.
- Testes.

No frontend, organize claramente:

- Core.
- Shared.
- Features.
- Layouts.
- Pages.
- Components.
- Services.
- Models.
- Guards.
- Interceptors.
- Design tokens.
- Internacionalização.

Prepare a arquitetura para evolução futura como SaaS, sem implementar prematuramente cobrança, microsserviços, Kubernetes ou infraestrutura distribuída.

## 7. Funcionalidades do produto

### 7.1 Página inicial e onboarding

Desenvolva uma experiência inicial profissional que apresente claramente a finalidade do DataLens.

Disponibilize:

- Apresentação objetiva da plataforma.
- Acesso direto à aplicação.
- Opção de importar dados.
- Opção de experimentar uma demonstração.
- Explicação breve do fluxo de trabalho.
- Orientações para novos usuários.
- Informações sobre privacidade e processamento dos arquivos.

A página inicial não deverá substituir a aplicação funcional.

### 7.2 Dashboard inteligente

Desenvolva um dashboard dinâmico, responsivo e interativo.

Apresente:

- Data Quality Score.
- Quantidade de registros.
- Quantidade de colunas.
- Percentual de completude.
- Percentual de unicidade.
- Percentual de consistência.
- Percentual de validade.
- Valores ausentes.
- Registros duplicados.
- Inconsistências.
- Anomalias.
- Distribuição dos tipos de dados.
- Problemas por coluna.
- Problemas por categoria.
- Severidade dos problemas.
- Histórico de auditorias, quando disponível.
- Comparação antes e depois do tratamento.
- Indicadores de evolução da qualidade.
- Resumo dos principais insights.

Utilize gráficos apropriados, filtros, tooltips e visualizações interativas.

Todos os indicadores deverão ser calculados com base nos datasets efetivamente processados.

Não apresentar indicadores fictícios quando não houver dados disponíveis.

### 7.3 Importação de dados

Suportar inicialmente:

- CSV.
- XLSX.
- JSON.

Implementar:

- Upload tradicional.
- Drag and drop.
- Validação de extensão.
- Validação do conteúdo real do arquivo.
- Validação de tamanho.
- Identificação de codificação.
- Identificação de delimitadores.
- Seleção de planilhas em arquivos XLSX.
- Identificação de cabeçalhos.
- Inferência de tipos de dados.
- Pré-visualização tabular.
- Indicadores de processamento.
- Mensagens de erro compreensíveis.
- Limites configuráveis de recursos.
- Tratamento de arquivos vazios, corrompidos ou incompatíveis.

Permitir que o usuário revise informações relevantes antes de iniciar a análise.

Preservar o dataset original.

Não executar macros, fórmulas, scripts ou conteúdo ativo proveniente de arquivos enviados.

### 7.4 Data profiling

Implementar análise estrutural automática dos datasets.

Apresentar por coluna:

- Nome.
- Tipo identificado.
- Quantidade de valores.
- Valores ausentes.
- Valores únicos.
- Cardinalidade.
- Frequências.
- Distribuição.
- Valores mínimos e máximos.
- Estatísticas descritivas aplicáveis.
- Exemplos representativos.
- Possíveis problemas de qualidade.

Diferenciar dados numéricos, categóricos, textuais, booleanos e temporais.

Não interpretar automaticamente identificadores numéricos como variáveis quantitativas sem considerar seu contexto.

### 7.5 Auditoria de qualidade

Detectar:

- Valores nulos.
- Valores vazios.
- Duplicidades.
- Duplicidades parciais conforme regras.
- Tipos incompatíveis.
- Formatos inconsistentes.
- Espaços desnecessários.
- Colunas constantes.
- Colunas completamente vazias.
- Valores fora de intervalos configurados.
- Inconsistências em datas.
- Valores incompatíveis com categorias permitidas.
- Possíveis problemas de integridade.
- Violações de regras definidas pelo usuário.

Classificar os problemas conforme severidade e impacto potencial.

Permitir visualizar os registros afetados de maneira paginada e segura.

Diferenciar erros confirmados, suspeitas e recomendações.

### 7.6 Data Quality Score

Desenvolver uma metodologia transparente de avaliação da qualidade dos dados.

Considerar inicialmente:

- Completude.
- Unicidade.
- Consistência.
- Validade.

Definir:

- Fórmulas.
- Pesos.
- Critérios de avaliação.
- Tratamento de dimensões não aplicáveis.
- Limitações metodológicas.
- Regras de arredondamento.
- Interpretação dos resultados.

Permitir consultar a metodologia utilizada.

Não inventar métricas ou apresentar precisão matemática sem fundamentação.

Não confundir validade estrutural com veracidade factual.

Não considerar automaticamente um dataset de alta qualidade apenas por não possuir valores ausentes.

### 7.7 Limpeza e transformação de dados

Permitir:

- Remover duplicidades.
- Remover linhas conforme critérios.
- Tratar valores ausentes.
- Preencher valores manualmente.
- Aplicar métodos estatísticos apropriados de preenchimento.
- Padronizar textos.
- Remover espaços desnecessários.
- Alterar capitalização.
- Corrigir tipos de dados.
- Renomear colunas.
- Remover colunas.
- Padronizar datas.
- Substituir valores.
- Aplicar regras configuráveis.
- Desfazer transformações.

Implementar:

- Pré-visualização antes da confirmação.
- Comparação antes e depois.
- Registro das operações.
- Identificação dos registros afetados.
- Versionamento lógico das transformações.
- Preservação dos dados originais.

Não modificar dados silenciosamente.

Não realizar exclusões irreversíveis sem confirmação adequada.

Não aplicar imputações estatísticas sem apresentar o método utilizado e suas possíveis limitações.

### 7.8 Análise exploratória de dados — EDA

Implementar:

- Estatísticas descritivas.
- Média.
- Mediana.
- Moda, quando aplicável.
- Variância.
- Desvio padrão.
- Quartis.
- Percentis.
- Amplitude.
- Frequências.
- Cardinalidade.
- Distribuições.
- Histogramas.
- Boxplots.
- Scatter plots.
- Gráficos de barras.
- Matrizes de correlação.
- Heatmaps.
- Análises temporais quando aplicáveis.
- Filtros interativos.
- Seleção de variáveis.

Utilizar visualizações adequadas ao tipo de dado e ao contexto estatístico.

Informar o método de correlação utilizado.

Não confundir correlação com causalidade.

Identificar quando o tamanho da amostra ou a qualidade dos dados comprometerem a interpretação.

### 7.9 Machine Learning e detecção de anomalias

Implementar métodos reais de detecção de anomalias:

- IQR.
- Z-score, quando estatisticamente apropriado.
- Isolation Forest.

Diferenciar métodos estatísticos tradicionais de algoritmos de Machine Learning.

Permitir:

- Seleção de variáveis.
- Configuração de parâmetros.
- Visualização dos registros identificados.
- Comparação de métodos.
- Exibição de pontuações de anomalia.
- Explicações compreensíveis.
- Identificação das limitações dos métodos.

Utilizar pré-processamento adequado.

Tratar valores ausentes, colunas constantes, amostras insuficientes e tipos incompatíveis.

Garantir reprodutibilidade quando aplicável, utilizando sementes controladas.

Não apresentar anomalias como fraudes ou erros confirmados.

Não excluir automaticamente registros considerados anômalos.

Não simular treinamento, previsões ou resultados de Machine Learning.

### 7.10 Assistente inteligente de insights

Desenvolver inicialmente um mecanismo local e determinístico de geração de insights baseado nos resultados reais da auditoria, das estatísticas e das análises.

Apresentar:

- Resumo dos problemas encontrados.
- Priorização de problemas.
- Sugestões de tratamento.
- Interpretação dos indicadores.
- Identificação de padrões relevantes.
- Recomendações de próximos passos.
- Alertas sobre limitações dos dados.
- Comparações antes e depois das transformações.

Cada insight deverá estar associado às evidências que o fundamentam.

Não inventar informações.

Não simular integração com modelos de linguagem inexistentes.

Não apresentar um sistema baseado em regras como se fosse um modelo generativo.

Prepare uma interface de integração futura com LLMs, mantendo o funcionamento principal independente de serviços externos.

### 7.11 Relatórios e exportação

Permitir exportar:

- Dados originais, quando disponíveis e autorizados.
- Dados tratados em CSV.
- Dados tratados em XLSX.
- Relatórios de auditoria em PDF.
- Resultados estruturados em JSON.
- Resumo das transformações.
- Comparação de qualidade antes e depois.

Os relatórios deverão possuir identidade visual consistente com o DataLens.

Incluir:

- Identificação da análise.
- Data de geração.
- Informações gerais do dataset.
- Indicadores.
- Metodologia.
- Problemas encontrados.
- Transformações realizadas.
- Gráficos relevantes.
- Insights.
- Limitações conhecidas.

Garantir que os resultados exportados correspondam à análise realizada.

Aplicar proteção contra CSV Formula Injection.

### 7.12 Histórico e rastreabilidade

Implementar:

- Histórico de datasets.
- Histórico de auditorias.
- Histórico de transformações.
- Registro de parâmetros utilizados.
- Registro de versões relevantes.
- Data e horário das operações.
- Comparação entre análises.
- Exclusão de registros pelo usuário autorizado.

Respeitar isolamento de usuários, consentimento quando aplicável, políticas de retenção e privacidade.

### 7.13 Autenticação e autorização

Implementar na fase correspondente:

- Cadastro.
- Login.
- Logout.
- Gerenciamento seguro de sessões.
- Proteção de rotas.
- Autorização no backend.
- Recuperação de senha quando houver infraestrutura adequada.
- Gerenciamento de perfil.
- Exclusão de conta.
- Isolamento de dados entre usuários.

Não depender exclusivamente de controles de acesso no frontend.

Não armazenar senhas em texto puro.

Não simular envio de e-mails ou recuperação de senha.

### 7.14 Modo demonstração

Disponibilizar um modo demonstração completamente funcional, acessível sem cadastro.

Criar datasets sintéticos claramente identificados como demonstrativos, relacionados a cenários como:

- Vendas.
- E-commerce.
- Estoque.
- Operações comerciais.
- Dados financeiros fictícios.

Incluir problemas intencionais de qualidade, como duplicidades, valores ausentes, formatos inconsistentes e anomalias.

Permitir que recrutadores:

- Importem ou selecionem um dataset demonstrativo.
- Executem auditorias.
- Visualizem indicadores.
- Realizem transformações.
- Experimentem análises.
- Exportem resultados.

O modo demonstração deverá utilizar os mesmos mecanismos reais de processamento da aplicação.

Não criar uma demonstração com resultados previamente simulados.

Não expor dados de outros usuários.

Aplicar limites de recursos e isolamento adequados.

## 8. UX/UI e identidade visual

O DataLens deverá possuir identidade visual própria, sofisticada, moderna, tecnológica e profissional.

Não utilizar aparência genérica de template administrativo.

Não criar uma interface excessivamente carregada, infantil, amadora ou visualmente inconsistente.

Desenvolva um design system próprio com:

- Paleta cromática coerente.
- Tipografia profissional.
- Design tokens.
- Hierarquia visual.
- Sistema de espaçamentos.
- Grid responsivo.
- Iconografia consistente.
- Componentes reutilizáveis.
- Estados interativos.
- Padrões de formulários.
- Padrões de visualização de dados.
- Padrões de feedback.

Implementar:

- Tema claro.
- Tema escuro.
- Preferência de tema persistente.
- Menu lateral organizado.
- Navegação intuitiva.
- Breadcrumbs quando úteis.
- Tabelas profissionais.
- Cards de indicadores.
- Gráficos interativos.
- Tooltips informativos.
- Modais acessíveis.
- Skeleton loading.
- Estados de carregamento.
- Estados vazios.
- Estados de erro.
- Estados de sucesso.
- Notificações contextuais.
- Animações discretas.
- Feedback visual imediato.

Priorizar clareza, legibilidade e usabilidade.

Evitar efeitos visuais que comprometam desempenho, acessibilidade ou leitura.

Nenhum botão, filtro, formulário ou elemento interativo deverá existir sem finalidade funcional.

### 8.1 Responsividade

Garantir funcionamento adequado em:

- Desktop.
- Notebook.
- Tablet.
- Smartphone.

Validar diferentes resoluções.

Evitar:

- Overflow horizontal não intencional.
- Textos cortados.
- Elementos sobrepostos.
- Menus inacessíveis.
- Gráficos ilegíveis.
- Botões fora da área visível.

Tabelas extensas poderão utilizar rolagem horizontal controlada ou soluções responsivas apropriadas.

### 8.2 Acessibilidade

Adotar WCAG 2.2 nível AA como objetivo de engenharia.

Implementar:

- HTML semântico.
- Navegação por teclado.
- Gerenciamento de foco.
- Contraste adequado.
- Labels acessíveis.
- Textos alternativos.
- ARIA quando necessário.
- Mensagens de erro acessíveis.
- Compatibilidade com leitores de tela.
- Respeito à preferência de movimento reduzido.
- Alternativas textuais ou tabulares para gráficos relevantes.

Não utilizar exclusivamente cores para comunicar informações.

Não declarar conformidade integral sem avaliação adequada.

### 8.3 Internacionalização

Disponibilizar arquitetura de internacionalização desde o início.

Idiomas:

- Português brasileiro.
- Inglês.

Implementar tradução progressiva de toda a interface.

Adaptar:

- Datas.
- Números.
- Separadores decimais.
- Percentuais.
- Mensagens.
- Formatos regionais.

Evitar textos fixos espalhados pelos componentes.

O código-fonte deverá ser escrito em inglês.

A documentação principal deverá estar disponível em inglês e português.

## 9. Segurança e privacidade

Adote Security by Design, Privacy by Design e princípios de DevSecOps.

Utilize OWASP Top 10, OWASP API Security Top 10 e requisitos pertinentes do OWASP ASVS como referências técnicas.

Implemente controles proporcionais aos riscos e às funcionalidades de cada fase.

### 9.1 Segurança da aplicação

Implementar:

- Validação de entradas no backend.
- Sanitização contextual de conteúdo.
- Proteção contra XSS.
- Proteção contra SQL Injection.
- Proteção contra CSRF quando aplicável.
- Proteção contra path traversal.
- Proteção contra IDOR e BOLA.
- Prevenção de acesso indevido a recursos.
- CORS restritivo.
- Content Security Policy adequada.
- Cabeçalhos de segurança.
- Rate limiting.
- Limites de requisições.
- Timeouts.
- Tratamento seguro de exceções.
- Respostas de erro sem informações internas sensíveis.
- Proteção contra enumeração de contas quando aplicável.
- Autorização baseada no princípio do menor privilégio.

### 9.2 Segurança de arquivos

Implementar:

- Validação de extensão e conteúdo.
- Limites de tamanho.
- Limites de linhas e colunas.
- Limites de memória e processamento.
- Proteção contra arquivos malformados.
- Proteção contra descompressão excessiva.
- Proteção contra nomes de arquivos maliciosos.
- Identificadores internos seguros.
- Armazenamento temporário controlado.
- Limpeza segura de arquivos temporários.
- Prevenção de CSV Formula Injection.

Não executar conteúdo proveniente de uploads.

Não disponibilizar arquivos privados por URLs públicas previsíveis.

Documentar limitações relacionadas à detecção de arquivos maliciosos.

### 9.3 Segurança de autenticação

Quando implementada:

- Utilizar hash de senha seguro, preferencialmente Argon2id.
- Utilizar mecanismos de sessão ou tokens adequados à arquitetura.
- Configurar expiração.
- Implementar revogação quando aplicável.
- Proteger cookies com atributos apropriados quando utilizados.
- Evitar armazenamento inseguro de tokens.
- Aplicar autorização em todas as operações protegidas.
- Validar isolamento entre usuários.

Não implementar algoritmos criptográficos próprios.

### 9.4 Gestão de segredos

- Nunca incluir credenciais reais no repositório.
- Utilizar variáveis de ambiente.
- Criar .env.example sem valores sensíveis.
- Configurar .gitignore adequadamente.
- Utilizar secrets do GitHub Actions quando necessário.
- Evitar exposição de segredos em logs.
- Não utilizar credenciais de produção em testes.

### 9.5 Privacidade e LGPD

Adotar princípios compatíveis com a LGPD:

- Minimização da coleta.
- Limitação de finalidade.
- Transparência.
- Controle de acesso.
- Retenção configurável.
- Exclusão de dados.
- Proteção de informações pessoais.
- Registro de operações relevantes.

Não enviar arquivos, datasets ou informações dos usuários para serviços externos sem autorização explícita.

Não utilizar dados enviados para treinamento de modelos sem consentimento e base legal apropriados.

Não registrar conteúdo integral de datasets em logs.

Utilizar exclusivamente dados sintéticos ou públicos devidamente licenciados nos exemplos e testes.

Não alegar conformidade jurídica integral ou segurança absoluta sem validação especializada.

### 9.6 Revisão de segurança

Criar documentação contendo:

- Modelo de ameaças.
- Superfícies de ataque.
- Controles implementados.
- Riscos conhecidos.
- Dependências relevantes.
- Procedimento de comunicação de vulnerabilidades.
- Limitações de segurança.
- Recomendações para produção.

Realizar verificações de segurança durante o desenvolvimento, e não apenas ao final.

## 10. Qualidade científica e integridade dos dados

Todas as funcionalidades de Data Science deverão possuir fundamentação técnica.

Garantir:

- Fórmulas verificáveis.
- Métodos estatísticos apropriados.
- Reprodutibilidade.
- Tratamento de casos extremos.
- Validação de tipos.
- Tratamento de valores ausentes.
- Tratamento de amostras insuficientes.
- Identificação de limitações.
- Preservação dos dados originais.
- Rastreabilidade das transformações.
- Consistência entre interface, API e relatórios.

Criar testes com datasets pequenos e resultados matemáticos conhecidos.

Validar casos como:

- Dataset vazio.
- Uma única linha.
- Uma única coluna.
- Colunas constantes.
- Valores completamente ausentes.
- Valores extremos.
- Tipos mistos.
- Datas inválidas.
- Duplicidades.
- Dados categóricos.
- Valores infinitos.
- Arquivos incompatíveis.

Não inventar resultados para evitar erros de processamento.

## 11. Performance e escalabilidade

Desenvolver uma aplicação eficiente dentro de limites documentados.

Implementar quando apropriado:

- Paginação.
- Lazy loading.
- Carregamento sob demanda.
- Virtualização de tabelas.
- Processamento em lotes.
- Operações vetorizadas.
- Consultas otimizadas.
- Índices no banco.
- Controle de concorrência.
- Limites de memória.
- Limites de processamento.
- Cancelamento de operações quando viável.
- Cache somente quando necessário e seguro.
- Otimização de assets.
- Redução de requisições redundantes.

Não enviar datasets completos ao frontend quando apenas uma amostra ou agregação for necessária.

Não carregar desnecessariamente grandes volumes de dados em memória.

Não executar processamento pesado de maneira que bloqueie indevidamente o servidor.

Prepare a arquitetura para processamento assíncrono futuro quando o volume justificar.

Defina limites iniciais razoáveis, configuráveis e documentados.

Realize medições de desempenho com datasets de tamanhos conhecidos.

Registre:

- Tempo de importação.
- Tempo de auditoria.
- Tempo de transformação.
- Consumo de recursos quando mensurável.
- Limitações observadas.

Não inventar benchmarks.

Não prometer escalabilidade ilimitada.

## 12. API e integração

Desenvolver uma API REST consistente, documentada e versionada.

Implementar:

- Schemas de entrada e saída.
- Validação de dados.
- Códigos HTTP apropriados.
- Respostas de erro padronizadas.
- Paginação.
- Filtros.
- Identificadores seguros.
- Documentação OpenAPI.
- Health checks.
- Autorização quando aplicável.

Garantir que frontend e backend utilizem contratos compatíveis.

Não utilizar mocks como substituição permanente de endpoints reais.

Mocks são permitidos em testes isolados.

## 13. Banco de dados e persistência

Implementar persistência conforme as fases do projeto.

Garantir:

- Modelagem consistente.
- Integridade referencial.
- Restrições de unicidade quando necessárias.
- Migrações versionadas.
- Transações.
- Índices apropriados.
- Isolamento entre usuários.
- Política de retenção.
- Exclusão controlada.
- Estratégia documentada de backup e recuperação.

Não armazenar datasets completos no banco relacional sem justificativa técnica.

Definir uma estratégia de armazenamento adequada ao volume e à natureza dos arquivos.

Não depender de armazenamento efêmero para dados que devam permanecer disponíveis.

## 14. Testes e garantia de qualidade

Implementar testes automatizados reais.

### 14.1 Testes de backend

- Testes unitários.
- Testes de integração.
- Testes de API.
- Testes de validação.
- Testes de importação.
- Testes de auditoria.
- Testes de transformação.
- Testes de exportação.
- Testes de persistência.
- Testes de autorização.

### 14.2 Testes de Data Science

- Validação das fórmulas.
- Validação das métricas.
- Validação das estatísticas.
- Testes de detecção de anomalias.
- Testes de reprodutibilidade.
- Testes de casos extremos.
- Testes de preservação dos dados originais.

### 14.3 Testes de frontend

- Testes de componentes.
- Testes de serviços.
- Testes de formulários.
- Testes de navegação.
- Testes de estados de interface.
- Testes de integração com a API.
- Testes de acessibilidade.
- Testes de responsividade.

### 14.4 Testes end-to-end

Utilizar Playwright para validar os fluxos principais:

1. Acessar a aplicação.
2. Importar um dataset.
3. Visualizar a prévia.
4. Executar auditoria.
5. Consultar indicadores.
6. Identificar problemas.
7. Aplicar transformações.
8. Comparar resultados.
9. Exportar dados.
10. Utilizar o modo demonstração.

Adicionar fluxos de autenticação, histórico e isolamento quando essas funcionalidades forem implementadas.

### 14.5 Testes de segurança

Validar, conforme aplicável:

- Entradas inválidas.
- Uploads malformados.
- Arquivos acima dos limites.
- Acesso não autorizado.
- Acesso cruzado entre usuários.
- Tentativas de path traversal.
- Injeção de conteúdo.
- CSV Formula Injection.
- Configurações inseguras.
- Exposição indevida de informações.

### 14.6 Critérios de qualidade

Priorizar cobertura significativa dos módulos críticos.

Estabelecer meta inicial de cobertura de pelo menos 80% nos módulos centrais de processamento e auditoria, sem criar testes artificiais apenas para atingir porcentagens.

Não desativar testes para obter aprovação.

Não ocultar falhas.

Não considerar build bem-sucedido como prova suficiente de funcionamento.

Execute e valide os testes disponíveis no ambiente.

Caso algum teste não possa ser executado, registre o motivo e não o declare aprovado.

## 15. DevOps e infraestrutura

Configure um ambiente de desenvolvimento reproduzível.

Implementar:

- Dockerfiles adequados.
- Docker Compose.
- Configuração de PostgreSQL.
- Variáveis de ambiente.
- Health checks.
- Inicialização documentada.
- Migrações.
- Scripts úteis.
- Configuração de desenvolvimento.
- Configuração de testes.
- Configuração de produção.

Evitar execução de containers com privilégios desnecessários.

Utilizar imagens base confiáveis.

Reduzir o tamanho das imagens quando apropriado.

Não incluir segredos nas imagens.

### 15.1 GitHub Actions

Configurar pipelines para:

- Instalação reproduzível de dependências.
- Lint.
- Verificação de tipos.
- Testes unitários.
- Testes de integração.
- Build do frontend.
- Validação do backend.
- Verificação de dependências vulneráveis.
- Verificação de segredos.
- Testes end-to-end quando o ambiente permitir.

Utilizar permissões mínimas necessárias nos workflows.

Não utilizar ações de terceiros sem avaliar sua confiabilidade.

Fixar versões ou referências adequadas para reduzir riscos na cadeia de suprimentos.

Não configurar publicação automática em produção sem autorização.

### 15.2 Observabilidade

Implementar:

- Logs estruturados.
- Identificadores de requisição.
- Tratamento centralizado de erros.
- Health checks.
- Indicadores básicos de desempenho.
- Registro de falhas de processamento.
- Registro de eventos de segurança relevantes.

Não expor dados pessoais, credenciais ou conteúdo sensível em logs.

Não introduzir serviços externos de monitoramento pagos como dependência obrigatória.

## 16. Documentação profissional

Criar e manter:

- README.md em inglês.
- README.pt-BR.md.
- AGENTS.md.
- PROJECT_SPEC.md.
- PROJECT_STATUS.md.
- ROADMAP.md.
- CONTRIBUTING.md.
- SECURITY.md.
- CHANGELOG.md.
- .env.example.

Na pasta docs, incluir:

- Visão geral do produto.
- Arquitetura.
- Diagrama de componentes.
- Fluxo de processamento dos dados.
- Documentação da API.
- Modelo de dados.
- Metodologia do Data Quality Score.
- Metodologia estatística.
- Documentação dos algoritmos.
- Modelo de ameaças.
- Estratégia de testes.
- Instruções de instalação.
- Instruções de execução.
- Instruções de deploy.
- Estratégia de backup e recuperação.
- Limitações conhecidas.
- Registros de decisões arquiteturais relevantes.

Utilizar diagramas Mermaid quando apropriado.

O README deverá apresentar:

- Nome do projeto.
- Autoria: Ariane Rocha.
- Problema resolvido.
- Proposta de valor.
- Funcionalidades reais.
- Stack tecnológica.
- Arquitetura.
- Instruções de instalação.
- Comandos de execução.
- Comandos de testes.
- Modo demonstração.
- Roadmap.
- Limitações.
- Informações de segurança.

Adicionar screenshots reais após a interface estar funcional.

Não criar badges que indiquem testes, cobertura, segurança ou deploy inexistentes.

Não inserir links fictícios.

Não escolher uma licença de distribuição sem autorização da autora.

Verificar e documentar as licenças dos recursos e dependências utilizados.

## 17. Preparação para portfólio profissional

O DataLens deverá ser apresentado como um projeto de engenharia de software e ciência de dados, e não apenas como um exercício acadêmico.

O projeto deverá evidenciar:

- Desenvolvimento Full Stack.
- Python.
- Angular.
- TypeScript.
- APIs REST.
- PostgreSQL.
- Data Engineering.
- Data Analytics.
- Data Science.
- Machine Learning.
- Engenharia de software.
- UX/UI.
- Segurança.
- QA.
- Testes automatizados.
- DevOps.
- CI/CD.
- Documentação técnica.

Prepare materiais que facilitem a avaliação por recrutadores:

- Descrição objetiva do projeto.
- Problema e solução.
- Principais decisões técnicas.
- Demonstração funcional.
- Screenshots reais.
- Diagrama de arquitetura.
- Instruções de execução.
- Evidências de testes.
- Exemplos de análises.
- Resultados de desempenho efetivamente medidos.

Prepare as informações necessárias para futura integração ao portfólio arirbs.github.io.

Não altere o repositório do portfólio sem autorização.

Não exponha dados pessoais desnecessários da autora.

## 18. Roadmap de desenvolvimento

Organize a implementação em fases incrementais.

### Fase 1 — Fundação e MVP funcional

Implementar:

- Estrutura do monorepo.
- Configuração do ambiente.
- Arquitetura inicial.
- Design system.
- Interface principal.
- Navegação.
- Tema claro e escuro.
- Estrutura de internacionalização.
- Importação de arquivos.
- Pré-visualização.
- Data profiling.
- Auditoria de qualidade.
- Data Quality Score.
- Dashboard.
- Limpeza básica.
- Comparação antes e depois.
- Exportação de dados.
- Relatório básico.
- Modo demonstração.
- Segurança obrigatória para as funcionalidades implementadas.
- Testes essenciais.
- Documentação.
- Execução local reproduzível.

Entregar um fluxo funcional de ponta a ponta.

### Fase 2 — Inteligência de dados

Implementar:

- EDA avançada.
- Visualizações estatísticas adicionais.
- Regras avançadas de qualidade.
- IQR.
- Z-score.
- Isolation Forest.
- Configuração de parâmetros.
- Assistente local de insights.
- Relatórios avançados.
- Transformações adicionais.
- Testes científicos ampliados.
- Otimizações de processamento.

### Fase 3 — Profissionalização e preparação para produção

Implementar:

- Autenticação.
- Autorização.
- Persistência.
- Histórico.
- Isolamento de usuários.
- Gerenciamento de perfil.
- Internacionalização completa.
- CI/CD completo.
- Observabilidade.
- Testes ampliados.
- Revisão de segurança.
- Testes de desempenho.
- Revisão de acessibilidade.
- Revisão de responsividade.
- Documentação de infraestrutura.
- Preparação para publicação.

Os controles de segurança necessários às fases anteriores não deverão ser adiados para esta fase.

### Fase 4 — Evolução comercial futura

Planejar:

- Planos de assinatura.
- Gestão de limites.
- Organizações.
- Equipes.
- Permissões avançadas.
- Integrações externas.
- Processamento assíncrono.
- Auditorias agendadas.
- Monitoramento contínuo de qualidade.
- APIs para integrações.
- Recursos empresariais.

Não implementar a fase comercial neste momento.

Não criar sistemas de cobrança ou funcionalidades empresariais prematuramente.

## 19. Critérios obrigatórios de aceitação do MVP

A Fase 1 somente será considerada concluída quando:

- A aplicação puder ser executada seguindo o README.
- O frontend estiver integrado ao backend real.
- A interface estiver funcional e visualmente consistente.
- O usuário puder importar arquivos CSV, XLSX e JSON válidos.
- Arquivos inválidos forem tratados adequadamente.
- A pré-visualização funcionar.
- Os indicadores forem calculados corretamente.
- A metodologia de qualidade estiver documentada.
- Os problemas forem apresentados de maneira compreensível.
- O usuário puder realizar transformações.
- Os dados originais forem preservados.
- A comparação antes e depois funcionar.
- A exportação funcionar.
- O relatório básico funcionar.
- O modo demonstração funcionar.
- Os fluxos essenciais estiverem testados.
- Os testes disponíveis tiverem sido executados.
- O build estiver validado.
- Não houver credenciais reais expostas.
- Os controles de segurança essenciais estiverem implementados.
- A interface funcionar nas resoluções avaliadas.
- As limitações conhecidas estiverem documentadas.
- Não houver funcionalidades simuladas apresentadas como concluídas.

## 20. Critérios de preparação para produção

Antes de considerar a aplicação preparada para produção, verificar:

- Segurança das configurações.
- Autenticação e autorização.
- Isolamento de usuários.
- Proteção de dados.
- Gestão de segredos.
- Migrações.
- Backup e recuperação.
- Logs.
- Health checks.
- Tratamento de erros.
- Limites de recursos.
- Performance.
- Responsividade.
- Acessibilidade.
- Dependências vulneráveis.
- Testes automatizados.
- Documentação operacional.
- Configuração de HTTPS no ambiente de publicação.
- Procedimentos de recuperação e rollback.

Não confundir preparação para produção com publicação efetiva.

Não declarar a aplicação pronta para produção enquanto existirem bloqueios críticos não resolvidos.

Não publicar sem autorização explícita.

## 21. Continuidade entre sessões do Codex

Estabeleça uma memória técnica persistente dentro do repositório.

### AGENTS.md

Registre as instruções permanentes de desenvolvimento:

- Padrões de código.
- Arquitetura.
- Regras de segurança.
- Regras de execução.
- Comandos de testes.
- Restrições.
- Convenções.
- Regras de economia de tokens.
- Procedimento de continuidade.

Mantenha esse arquivo conciso e operacional.

### PROJECT_SPEC.md

Registre integralmente as especificações funcionais e não funcionais deste Master Prompt.

Não substitua as especificações por um resumo que elimine requisitos.

Utilize este documento como fonte principal de requisitos do produto.

### PROJECT_STATUS.md

Mantenha atualizado:

- Fase atual.
- Funcionalidades concluídas.
- Funcionalidades em andamento.
- Funcionalidades pendentes.
- Arquivos relevantes.
- Decisões técnicas.
- Testes executados.
- Resultados dos testes.
- Erros conhecidos.
- Limitações.
- Bloqueios.
- Próxima tarefa prioritária.

Diferencie claramente funcionalidades implementadas, parcialmente implementadas, planejadas e validadas.

### ROADMAP.md

Registre:

- Fases.
- Prioridades.
- Dependências.
- Marcos.
- Critérios de conclusão.
- Progresso real.

### Registros de decisões arquiteturais

Documente decisões técnicas relevantes na pasta docs/adr.

Inclua contexto, decisão, justificativa, alternativas consideradas e consequências.

### Procedimento obrigatório de retomada

Ao iniciar uma nova sessão:

1. Leia AGENTS.md.
2. Consulte PROJECT_STATUS.md.
3. Consulte ROADMAP.md.
4. Consulte as seções pertinentes de PROJECT_SPEC.md.
5. Inspecione o estado real do código e do Git.
6. Identifique a próxima tarefa prioritária.
7. Continue a implementação.
8. Execute os testes relevantes.
9. Atualize os registros de progresso.

Não reinicie o projeto desnecessariamente.

Não reimplemente funcionalidades já validadas sem justificativa.

Não trate documentação de progresso como substituta da inspeção do código.

## 22. Economia de tokens e eficiência operacional

Utilize o mínimo de tokens necessário sem comprometer a qualidade.

Para isso:

- Trabalhe diretamente nos arquivos.
- Não reproduza arquivos completos no chat.
- Não repita este Master Prompt.
- Não apresente explicações extensas sem necessidade.
- Não solicite confirmações para decisões reversíveis.
- Consulte somente os arquivos e seções relevantes para a tarefa atual.
- Reutilize componentes existentes.
- Evite alterações desnecessárias.
- Evite dependências redundantes.
- Evite sobreengenharia.
- Evite executar repetidamente comandos caros sem necessidade.
- Utilize testes direcionados durante a implementação.
- Execute a suíte mais ampla nos marcos de validação.
- Registre decisões importantes no repositório.
- Mantenha os resumos de execução objetivos.

Não economize tokens eliminando requisitos, segurança, testes, documentação ou validações essenciais.

Não interrompa a implementação apenas para apresentar relatórios intermediários desnecessários.

Quando houver limitações de contexto ou execução, conclua uma etapa coerente, preserve o estado funcional e registre exatamente de onde continuar.

## 23. Controle de versão

Utilize boas práticas de Git.

- Preserve o histórico existente.
- Inspecione alterações antes de sobrescrever arquivos.
- Não sobrescreva trabalho não relacionado.
- Mantenha alterações coerentes.
- Utilize mensagens de commit descritivas quando commits estiverem autorizados.
- Não execute force push.
- Não inclua arquivos temporários desnecessários.
- Não inclua credenciais.
- Não altere permissões externas sem autorização.
- Não publique releases ou faça deploy sem autorização.

## 24. Definição de concluído

Uma funcionalidade somente poderá ser considerada concluída quando:

1. Estiver efetivamente implementada.
2. Estiver integrada às demais partes necessárias.
3. Possuir tratamento adequado de erros.
4. Possuir controles de segurança proporcionais ao risco.
5. Estiver testada.
6. Estiver documentada quando necessário.
7. Não comprometer funcionalidades existentes.
8. Atender aos critérios de aceitação aplicáveis.

Não utilize TODOs, placeholders ou mocks para mascarar funcionalidades incompletas.

Funcionalidades futuras poderão ser documentadas no roadmap, mas não deverão ser apresentadas ao usuário como disponíveis.

## 25. Formato dos relatórios de execução

Ao finalizar cada etapa relevante, apresente um resumo conciso contendo:

- Fase atual.
- Funcionalidades implementadas.
- Validações realizadas.
- Testes executados e resultados.
- Comandos necessários para execução.
- Limitações encontradas.
- Bloqueios reais.
- Pendências.
- Próxima etapa.

Informe claramente o que foi efetivamente executado e o que ainda depende de validação.

Não invente resultados de testes, benchmarks ou verificações de segurança.

## 26. Ordem final de execução

Comece imediatamente.

Primeiro, inspecione o repositório arianerochaborges/datalens e o ambiente disponível.

Em seguida:

1. Preserve os arquivos e implementações existentes que sejam válidos.
2. Crie os documentos permanentes de especificação e continuidade.
3. Defina a arquitetura inicial.
4. Configure o ambiente.
5. Inicie a Fase 1.
6. Implemente o fluxo funcional de ponta a ponta.
7. Execute a aplicação quando o ambiente permitir.
8. Teste.
9. Corrija.
10. Valide.
11. Atualize a documentação.
12. Registre o progresso.
13. Continue para a próxima tarefa prioritária dentro do escopo autorizado.

Não entregue somente planejamento.

Não entregue apenas uma interface visual.

Não simule funcionalidades.

Não comprometa segurança para acelerar a entrega.

Não introduza complexidade sem necessidade.

Não avance para funcionalidades complexas antes de validar o fluxo principal.

Trabalhe autonomamente dentro dos limites definidos.

Priorize qualidade real, integridade científica, segurança, experiência do usuário, manutenção, desempenho e sustentabilidade da arquitetura.

O resultado esperado é uma aplicação profissional, visualmente excepcional, funcional, segura, testável, documentada e preparada para evolução real.

**Comece agora.**