# Backup e recuperação de contas

O utilitário gera um snapshot lógico criptografado das contas locais. Ele guarda a versão da migração, os perfis e os hashes de senha. Sessões e resumos são recriados como tabelas vazias. Os usuários precisam entrar novamente após restaurar. Resumos excluídos ou vencidos não reaparecem pelo backup de contas.

Use Linux, GnuPG e clientes PostgreSQL compatíveis com a versão do servidor. Configure PGHOST, PGPORT, PGUSER e PGDATABASE para a conexão de administração. Use o mecanismo de autenticação do PostgreSQL e mantenha credenciais fora da linha de comando. Defina DATALENS_BACKUP_KEY_FILE para um arquivo privado com uma frase secreta aleatória de pelo menos 32 caracteres. Guarde a chave separadamente dos backups.

```sh
.venv/bin/python -m backend.account_backup backup /caminho/contas.gpg
# Reconfigure PGDATABASE e a conexão para o banco de recuperação vazio.
.venv/bin/python -m backend.account_backup restore /caminho/contas.gpg
```

O backup recusa sobrescrever arquivos existentes. A restauração usa GPG para verificar a integridade antes de aplicar o SQL em uma transação. A ferramenta exige um esquema public vazio no destino. Execute com o aplicativo fora do destino e use apenas cópias de origem confiável. Reaplique permissões, aponte DATALENS_DATABASE_URL para o banco restaurado e confira o esquema com `.venv/bin/alembic -c backend/alembic.ini check`. Login, comparação de contagens e teste de exclusão devem ser feitos no ambiente de verificação antes de redirecionar a aplicação.

Uma cópia antiga pode reintroduzir uma conta excluída ou uma credencial substituída. Defina o prazo das cópias, controle a custódia da chave e reconcilie exclusões e trocas de senha após uma recuperação real. Os snapshots usam memória para a etapa em claro e se destinam a bancos locais pequenos.

Execute `make recovery` com initdb, pg_ctl, createdb, pg_dump, pg_restore e psql no PATH. O ensaio sobe um PostgreSQL temporário restrito a um socket privado e cobre arquivo truncado, destino ocupado, login restaurado e descarte de sessões e resumos.

## Operação de retenção em homologação

Use um agendador externo e uma conexão de execução dedicada. Como configuração inicial, execute `.venv/bin/python -m backend.purge_sessions` a cada 15 minutos com a mesma URL e o mesmo SESSION_IDLE_MINUTES do aplicativo. Monitore falhas e a data da última execução. O prazo escolhido pelo usuário controla imediatamente a leitura do resumo. O expurgo remove os registros vencidos fisicamente no próximo processamento bem-sucedido.

Para homologação com identidades sintéticas, um ponto de partida é uma cópia diária de contas com sete dias de retenção e um ensaio de restauração antes de cada mudança de versão. Use o local aprovado para cópias, defina responsáveis, verifique o inventário e registre o tempo real de recuperação. A frequência, o prazo das cópias e as metas de recuperação para dados reais exigem decisão do operador conforme a finalidade e os requisitos do ambiente.
