# Saúde e prontidão

Use `GET /api/v1/health` para verificar se o processo responde. A verificação padrão da imagem Docker usa esse endpoint.

Use `GET /api/v1/ready` antes de direcionar tráfego para uma nova instância. Em modo demonstração, a rota retorna HTTP 200 sem depender do PostgreSQL. Com contas ativas, a rota abre uma conexão usando a credencial de execução, compara a revisão instalada com a revisão incluída na aplicação e verifica acesso de leitura às tabelas usadas pelo serviço. A resposta contém apenas o estado geral. Um banco indisponível, uma migração incompatível ou uma tabela inacessível fazem a rota retornar HTTP 503. A consulta às tabelas pede zero linhas e evita ler registros de conta.

Conceda ao usuário de execução acesso de leitura a alembic_version junto com as permissões de aplicação. Reserve a criação e alteração de tabelas à credencial de migração. Configure a sonda para admitir o tempo de conexão do PostgreSQL e mantenha a sonda de tráfego separada da política de reinício. A rota verifica compatibilidade de revisão e leitura do esquema. Os testes de cadastro, gravação e exportação verificam as demais permissões e dependências.

## Mudança de versão e recuperação

1. Registre o identificador da imagem aprovada e a revisão do banco. Valide o backup de contas em um banco separado e registre o efeito da recuperação sobre sessões e resumos.
2. Aplique as migrações da versão candidata em homologação. Espere HTTP 200 em /api/v1/ready e confira saúde, análise e fluxo de contas. Use `make docker-smoke IMAGE=<tag>` após construir a imagem para exercitar o modo demonstração no contêiner.
3. Se a versão candidata falhar, retire-a do roteamento. A versão anterior pode voltar a receber tráfego se passar na verificação de prontidão com o esquema atual. Para versões incompatíveis, use um ambiente de recuperação isolado com a revisão compatível e valide a recuperação antes de redirecionar o tráfego. Preserve o banco original para reconciliar alterações posteriores ao backup.
4. Confira novamente login e operações principais atrás do proxy. Registre a revisão servida e as verificações feitas.

Consulte [proxy HTTPS](proxy.md) e [backup e recuperação](recovery.md).

## Contas em Docker com HTTPS local

Com uma imagem DataLens construída, execute `make docker-account-smoke IMAGE=datalens-phase3-local` no host do daemon. O ensaio usa Docker, OpenSSL, Chromium com Playwright e os binários `initdb` e `pg_ctl` do PostgreSQL no PATH. O diretório temporário precisa ser acessível para montagem pelo daemon.

O ensaio cria um banco temporário com senha aleatória e acessível por socket Unix. Um proxy em loopback termina HTTPS usando certificado temporário. Chromium aceita apenas a chave desse certificado para a exceção local. A rota de prontidão deve retornar 503 antes da migração e 200 depois dela. O fluxo cria uma conta sintética, verifica os atributos do cookie, salva e compara resumos, sai, entra novamente e exclui a conta. O contêiner e o banco são encerrados ao final.

Este ensaio fornece evidência local para o modo com contas atrás de uma terminação TLS. O proxy real de homologação, o certificado público, a renovação, as redes externas e os papéis de banco do ambiente ainda exigem verificação própria.
