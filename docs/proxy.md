# Validação de HTTPS e proxy reverso

O modo local usa HTTP em loopback. Em um ambiente de homologação, configure uma origem HTTPS exata para a área de contas. O proxy deve ser o único serviço exposto e o backend deve aceitar conexões apenas do proxy. Os limites por cliente usam o endereço informado pelo servidor ASGI.

## Exemplo com Caddy no mesmo host

Substitua o domínio pelo de homologação e configure a resolução e o certificado conforme o ambiente. Com Caddy como primeiro proxy, use a configuração abaixo. O Caddy constrói os cabeçalhos de encaminhamento com base na conexão recebida. Preserve Origin e Host para a aplicação.

```caddyfile
datalens.example.org {
	reverse_proxy 127.0.0.1:4200
}
```

Configure o backend no mesmo host e inicie com a origem exata. As variáveis de banco e segredos seguem o procedimento de contas. Execute as migrações antes de iniciar o backend.

```sh
export DATALENS_ORIGIN=https://datalens.example.org
.venv/bin/uvicorn backend.main:app --host 127.0.0.1 --port 4200 \
  --proxy-headers --forwarded-allow-ips 127.0.0.1 --no-access-log
```

Em contêineres separados, restrinja a rede e use na lista de confiança o endereço do proxy nessa rede. Evite uma lista de confiança aberta. Se houver CDN ou balanceador adicional, configure a cadeia de confiança no proxy e verifique em homologação que cabeçalhos enviados pelo navegador são substituídos. Os comandos padrão e a imagem Docker mantêm os cabeçalhos de proxy desativados para execução direta. Se outros usuários ou processos do host puderem alcançar o backend local, use uma fronteira de rede exclusiva para o proxy.

O contador de solicitações é local a cada processo. Mantenha um processo para preservar o teto atual e configure limites compartilhados no gateway antes de escalar. Configure timeout e limite de corpo no proxy de acordo com o tamanho Base64 aceito pela aplicação. Preserve Content-Length nas requisições JSON.

## Verificação

`make proxy-smoke` inicia um backend e um proxy de teste em portas efêmeras de loopback. O teste gera um certificado temporário e verifica o certificado pelo cliente. Com endereços de origem separados, o teste confirma que o primeiro cliente atinge seu limite, o segundo ainda consegue analisar uma tabela e o teto global continua valendo. Também verifica que cabeçalhos de encaminhamento de fontes fora da lista de confiança são ignorados. Execute com Linux e OpenSSL.

Em homologação, confira o certificado público, a renovação, o isolamento da porta do backend e o fluxo de login atrás do proxy escolhido. Verifique cookies Secure e HttpOnly, origem estrita, respostas sem cache e distribuição dos limites com clientes em redes distintas. O ensaio de loopback exercita Uvicorn com um relay de teste.
