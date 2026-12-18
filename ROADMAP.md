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

## Marcos e dependências

1. Fluxo local da fase 1 validado nos cenários de PROJECT_STATUS.md. Manter os critérios da seção 19 de PROJECT_SPEC.md como regressão.
2. Fase 2 revisada no ambiente local. Validados exploração interativa, análise por pares e por mês, regras simples, recomendações priorizadas, imputação, padronização de datas, relatórios com exploração e três detectores univariados. Também validados renomeação, remoção reversível, substituição, conversão explícita, chaves compostas e medições perto dos limites locais. Verificado o limite de dois trabalhos simultâneos e a recuperação após 429. Validados filtros e paginação no servidor, 72 solicitações em pares, impressão de 80 colunas e comparação de referência dos três detectores. Manter como regressão.
3. Fase 3 em andamento. Contas opcionais, limites por cliente, sessão em várias abas, recuperação criptografada de contas e histórico de resumos privados passaram pela validação local. Ensaio HTTPS com limites por cliente aprovado em loopback. Prontidão da API verifica o acesso ao esquema PostgreSQL e a revisão Alembic. A navegação por teclado e dez estados da interface têm teste de regressão de acessibilidade no Chromium. A imagem atual passou pelos testes Docker locais no modo demonstração e com contas, PostgreSQL e TLS em loopback. A fase de produção exige verificar o proxy de homologação, validar limites compartilhados se houver múltiplos processos, definir retenção operacional e verificar integralmente a seção 20 de PROJECT_SPEC.md.
4. A fase comercial depende de autorização futura. Sem implementação nesta etapa.
