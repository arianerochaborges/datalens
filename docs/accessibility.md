# Verificações de acessibilidade

O objetivo de engenharia é WCAG 2.2 AA. Com o build disponível e o servidor local ativo, `make accessibility` usa Chromium e a versão fixada de axe-core. O CI executa a mesma verificação antes da regressão de navegador.

O ensaio examina o painel, Dados, Exploração, Auditoria, Limpeza, Histórico e Relatórios usando a demonstração. Também inclui o diálogo de importação, a navegação móvel e a tabela de dados em tema escuro com largura de 390 px. A parte de teclado verifica o atalho para o conteúdo, foco no título ao mudar de rota, fechamento do diálogo com retorno de foco, abertura e fechamento do menu móvel e rolagem horizontal da tabela.

Em tela estreita, abrir o menu coloca o foco na navegação e torna o conteúdo atrás do menu inativo. Escape e o botão de fechamento devolvem o foco ao acionador. Selecionar uma página fecha o menu e posiciona o foco no título. Em tela larga, a preferência de exibir ou recolher a barra lateral é preservada entre páginas. A tabela de dados usa uma região nomeada que pode receber foco para rolagem.

O conjunto é uma regressão parcial. A avaliação formal ainda precisa incluir leitores de tela, zoom e reflow, outros navegadores, rotas autenticadas, estados de erro e alternativas de conteúdo para todos os gráficos.
