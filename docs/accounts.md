# Contas locais com PostgreSQL

Sem configuração adicional, o DataLens abre a demonstração e oculta as ações de conta. Os endpoints de processamento continuam acessíveis sem login em ambos os modos. A autenticação protege o perfil e as operações privadas da própria conta. A análise aberta fica em memória. Com uma conta, a tela Histórico permite salvar e comparar resumos privados. Tema e idioma permanecem no navegador.

## Ativação para desenvolvimento

Use Python 3.12, o ambiente de `make install`, a interface de `make build` e um banco PostgreSQL dedicado e vazio. O exemplo pressupõe um banco local chamado datalens com autenticação por usuário do sistema via socket Unix. Para outro ambiente, injete a URL de conexão pelo gerenciador de segredos. O programa lê variáveis exportadas pelo processo. Ele não carrega arquivos .env automaticamente.

```sh
export DATALENS_DATABASE_URL='postgresql+psycopg:///datalens'
export DATALENS_ORIGIN='http://127.0.0.1:4200'
make migrate
make serve
```

Abra a origem configurada exatamente como escrita. A API exige HTTPS fora de localhost e 127.0.0.1. Em HTTPS, use um proxy confiável que preserve a origem e um usuário de banco restrito para execução. Separe permissões de migração das permissões de execução antes de considerar um ambiente compartilhado. Use um perfil de navegador dedicado para desenvolvimento local, pois cookies não separam portas no mesmo host.

Em **Entrar**, escolha **Criar conta**. O formulário exige nome, e-mail e senha de 12 a 128 caracteres. **Minha conta** permite editar o nome, alterar a senha, sair ou excluir a conta. Exporte os resultados antes de mudar de conta. As transições de autenticação recarregam o aplicativo, com aviso às demais abas da mesma origem via BroadcastChannel. As abas consultam o prazo de expiração e revalidam a sessão ao voltar ao primeiro plano. A troca de senha encerra todas as sessões. A exclusão exige a senha atual e remove usuário, credencial e sessões do banco ativo. Não há confirmação por e-mail nem recuperação de senha.

## Operação

- O padrão é 30 minutos de inatividade na API de conta e 720 minutos de duração absoluta. Ajuste SESSION_IDLE_MINUTES e SESSION_MAX_MINUTES no servidor e na rotina de limpeza. As consultas de análise pública não estendem a sessão privada.
- A API verifica validade a cada operação privada. Execute `.venv/bin/python -m backend.purge_sessions` periodicamente para remover sessões revogadas ou expiradas e resumos vencidos. O agendamento cabe ao operador.
- As tentativas com senha têm tetos de 10 por e-mail, 12 por endereço de rede e 36 por processo a cada minuto. Contas e análises têm filas independentes. Atrás de proxy, configure a lista de confiança e verifique os limites conforme [o guia de HTTPS](proxy.md). Use um único processo para esta versão.
- A migração 0001 cria users, credentials e sessions. A 0002 acrescenta audit_summaries. A reversão elimina as tabelas correspondentes. Os testes executam a reversão somente em esquema descartável. Não reverta em um banco com contas reais sem plano de restauração.
- Não registre corpos HTTP, parâmetros SQL, cookies, cabeçalhos de autenticação ou URLs de conexão. Configure também as políticas do proxy e do PostgreSQL para evitar dados pessoais nos logs.

## Verificação

Use um banco de teste separado. A suíte cria um esquema aleatório em cada caso e o remove no encerramento. Sem DATALENS_TEST_DATABASE_URL, quatro testes de integração são ignorados.

```sh
export DATALENS_TEST_DATABASE_URL='postgresql+psycopg:///datalens_test'
make check
```

Para o teste de navegador, execute os comandos abaixo em um ambiente de teste exclusivo. Com o servidor ativo, rode `make auth-e2e` em outro terminal. A rotina cria e exclui uma conta sintética. Um teste interrompido pode deixar uma conta de teste no banco.

```sh
export DATALENS_DATABASE_URL="$DATALENS_TEST_DATABASE_URL"
export DATALENS_ORIGIN='http://127.0.0.1:4211'
make migrate
.venv/bin/uvicorn backend.main:app --port 4211 --no-access-log
```

Em **Histórico**, selecione o prazo e confirme cada gravação. É possível comparar dois resumos ou comparar com a auditoria aberta e excluir registros da própria conta. A cota é de 100 resumos ativos por conta. Consulte [retenção de resumos](adr/007.md) e [backup e recuperação](recovery.md).
