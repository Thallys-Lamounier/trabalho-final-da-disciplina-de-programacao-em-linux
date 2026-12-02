# Trabalho final da disciplina de Programação em Linux

CENTRO FEDERAL DE EDUCAÇÃO TECNOLÓGICA DE MINAS GERAIS
Unidade de Divinópolis

Engenharia de Computação | Programação Linux

Trabalho final
Redis + API Python

Fundamentos de Docker e serviços com Docker Compose

Tema 5 - armazenamento, consulta e persistência de valores

THALLYS EDUARDO DIAS LAMOUNIER

Professor: Tiago Alves de Oliveira

Divinópolis, 1 de dezembro de 2026

Data de entrega: 2 de dezembro de 2026

Validação registrada: 31/31 verificações aprovadas em Linux, com evidências de comunicação e persistência.

## 1. Objetivo e fundamentos

O trabalho implementa um ambiente reprodutível com Docker Compose para armazenar e consultar valores por uma API Python integrada ao Redis. O tema 5 foi escolhido entre os serviços disponíveis no enunciado. Além do requisito funcional principal, a solução demonstra atualização, exclusão, tratamento de erros, comunicação entre containers e persistência após sua recriação.

Redis é um servidor de estruturas de dados que mantém o conjunto de trabalho em memória e pode registrar alterações em disco. É utilizado, por exemplo, em cache, sessões e contadores. Neste projeto, cada registro é um par chave/valor do tipo texto. A chave recebida pela API ganha o prefixo pl:, permitindo identificar os dados do laboratório.

Flask recebe as requisições HTTP e define as rotas. A biblioteca redis-py envia os comandos PING, SET, GET e DEL ao Redis. Gunicorn executa a aplicação em processos de trabalho no container Linux. A interface HTML serve como cliente da mesma API; ela não armazena os valores em variáveis persistentes do navegador.

## 2. Arquitetura e decisões

```text
Cliente HTTP / navegador
        | 127.0.0.1:8000
        v
[api: Flask + Gunicorn] -- rede backend / DNS redis --> [redis:6379]
                                                             |
                                                             v
                                                    [volume redis_data]
```

| Elemento | Papel e configuração |
| --- | --- |
| Container api | Código Python, Gunicorn com dois workers, porta interna 8000 e usuário sem privilégios de root. |
| Container redis | Servidor Redis com AOF habilitado; porta 6379 acessível pela rede do projeto, sem publicação no host. |
| Rede backend | Rede bridge criada pelo Compose. A API resolve o nome redis por DNS interno. |
| Volume redis_data | Montado em /data. Permanece após docker compose down e é reutilizado na nova criação. |
| Variáveis | REDIS_URL indica o banco lógico zero. API_PORT controla somente a porta externa, com padrão 8000. |

As imagens oficiais estão fixadas por digest e os pacotes Python por versão. Isso evita que uma alteração futura de uma tag modifique silenciosamente o ambiente validado. Os healthchecks distinguem um processo iniciado de um serviço pronto para uso.

## 3. Instalação do Docker e Compose

Roteiro para uma instalação limpa do Ubuntu 24.04 LTS. Em uma máquina com Docker ou containerd já instalado, é necessário conferir possíveis conflitos antes de alterar pacotes. Os comandos seguem o enunciado e a documentação oficial do Docker.

```bash
sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
  -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin
docker --version
docker compose version
sudo systemctl status docker --no-pager
sudo docker run --rm hello-world
```

A chave GPG permite conferir a assinatura dos pacotes. O arquivo docker.sources configura o repositório oficial para a versão e a arquitetura da máquina. O Engine gerencia os containers; o plugin Compose interpreta a definição dos serviços. Se o daemon estiver parado, use sudo systemctl start docker.

### Permissões e ambiente efetivamente utilizado

É possível manter sudo nos comandos Docker. A inclusão no grupo docker é opcional e concede privilégios equivalentes aos de administrador. Em uma máquina apropriada para isso, os comandos são:

```bash
sudo usermod -aG docker "$USER"
newgrp docker
```

A validação deste trabalho ocorreu no Ubuntu do GitHub Actions, onde o Docker já estava instalado. Foram consultadas as versões e executado o container hello-world. O roteiro acima é a instrução de reprodução em uma instalação limpa, e não um registro de instalação manual no computador Windows utilizado para preparar os arquivos.

```text
Docker version 28.0.4, build b8034c0
Docker Compose version v2.38.2
Servidor: 28.0.4 / Ubuntu 24.04.5 LTS / x86_64
```

## 4. Docker Compose comentado

O arquivo docker-compose.yml abaixo é o mesmo utilizado nos testes. Cada linha funcional possui um comentário. A numeração serve apenas à leitura no relatório; o arquivo executável no repositório não contém essa numeração.

### 4.1. Projeto, Redis e persistência

```yaml
name: trabalho-pl # Prefixo dos recursos; o teste usa -p para isolar seu ambiente.
services: # Agrupa os dois serviços da aplicação.
  redis: # Nome utilizado pelo DNS interno do Docker.
    image: redis:8-alpine@sha256:5af80107c1eeecb484a2269b80a26d12bfa6521787da4663bd9f19f60a163483 # Imagem oficial fixada.
    command: ["redis-server", "--appendonly", "yes", "--appendfsync", "everysec"] # Habilita persistência AOF.
    volumes: # Define os dados que sobrevivem à recriação.
      - redis_data:/data # Monta o volume nomeado no diretório de dados do Redis.
    networks: # Conecta o Redis à rede compartilhada pela API.
      - backend # A porta 6379 não é publicada no host.
    healthcheck: # Verifica se o serviço já aceita comandos.
      test: ["CMD", "redis-cli", "ping"] # Espera uma resposta PONG.
      interval: 3s # Intervalo entre verificações.
      timeout: 2s # Tempo máximo de cada verificação.
      retries: 10 # Quantidade de falhas antes de marcar como não saudável.
      start_period: 5s # Tolerância inicial para a partida.
    restart: unless-stopped # Reinicia após falhas, respeitando parada manual.
```

O volume mantém os arquivos do Redis fora da camada gravável do container. O comando redis-server habilita AOF: as operações de escrita passam a compor um registro que permite recuperar o estado. A política everysec sincroniza esse registro periodicamente, mas não substitui backup e pode perder aproximadamente um segundo de dados em uma falha abrupta.

Neste trabalho, a evidência de persistência usa parada normal e recriação dos containers. Ela não demonstra recuperação após corrupção do volume ou perda do disco. O serviço redis não possui uma seção ports, evitando publicação da porta do banco no host.

## 4.2. API, rede e volume

```yaml
  api: # Serviço HTTP implementado em Python.
    build: . # Constrói a imagem com o Dockerfile deste diretório.
    environment: # Configuração recebida pela aplicação.
      REDIS_URL: redis://redis:6379/0 # Usa o nome do serviço e o banco lógico zero.
    ports: # Publicação de porta somente na interface local do host.
      - "127.0.0.1:${API_PORT:-8000}:8000" # Porta externa configurável; interna fixa.
    depends_on: # Define a dependência de inicialização.
      redis: # O banco precisa estar pronto antes da API.
        condition: service_healthy # Aguarda o healthcheck do Redis.
    networks: # Rede de comunicação com o banco.
      - backend # Permite resolver o hostname redis.
    healthcheck: # Verifica HTTP e a conexão da aplicação com o banco.
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"] # Exige HTTP 200.
      interval: 5s # Intervalo das consultas de saúde.
      timeout: 3s # Limite de execução da verificação.
      retries: 10 # Tentativas até considerar o serviço indisponível.
      start_period: 10s # Tolerância para a inicialização do Gunicorn.
    restart: unless-stopped # Recupera o processo após encerramento inesperado.
networks: # Declara a rede do projeto.
  backend: # Nome lógico usado pelos serviços.
    driver: bridge # Rede local do host Docker; não é uma rede pública.
volumes: # Declara o armazenamento persistente.
  redis_data: {} # Volume gerenciado pelo Docker, independente do container.
```

A publicação 127.0.0.1:${API_PORT:-8000}:8000 limita a escuta do host à interface local. Dentro do container, Gunicorn escuta em 0.0.0.0:8000 para que o encaminhamento de porta alcance o processo. A URL do Redis usa redis, e não localhost: localhost dentro da API apontaria para o próprio container.

depends_on com service_healthy aguarda o PING do Redis antes de iniciar a API. O healthcheck da API chama /health, que também consulta o banco. A política restart recupera processos encerrados; por si só, ela não reinicia um container apenas porque seu healthcheck ficou unhealthy.

### Imagem e configuração

O Dockerfile copia requirements.txt, instala versões fixadas, copia o código e muda para o usuário appuser (UID 10001). A execução é feita por Gunicorn, sem usar o servidor de desenvolvimento do Flask. .dockerignore limita o contexto de construção aos arquivos necessários. .env.example contém apenas API_PORT=8000; não há credenciais reais no projeto.

## 5. Execução e contrato HTTP

```bash
cp .env.example .env
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
curl -i http://127.0.0.1:8000/health
curl -i -X PUT http://127.0.0.1:8000/api/valores/disciplina \
  -H 'Content-Type: application/json' \
  -d '{"valor":"Programação em Linux"}'
curl -i http://127.0.0.1:8000/api/valores/disciplina
docker compose exec redis redis-cli GET pl:disciplina
```

A interface de demonstração está em http://127.0.0.1:8000. O botão Salvar valor executa PUT; Consultar executa GET; Excluir executa DELETE. Caso API_PORT seja alterada, a URL do cliente também deve usar a nova porta.

| Operação | Resposta |
| --- | --- |
| GET /health | 200 com status ok e Redis PONG; 503 quando o banco está indisponível. |
| PUT /api/valores/<chave> | 200 após criar ou substituir o valor de uma chave. |
| GET /api/valores/<chave> | 200 com chave e valor; 404 se a chave não existe. |
| DELETE /api/valores/<chave> | 204 sem corpo; 404 para chave inexistente. |

PUT recebe um objeto JSON apenas com o campo valor, do tipo texto, com no máximo 4096 caracteres. Strings vazias são válidas. A chave admite até 64 letras ASCII, números, hífen e sublinhado. Requisições inválidas retornam 400; corpos acima de 32 KiB, 413; métodos não permitidos, 405. Exceções de comunicação com o Redis são convertidas em HTTP 503.

### Ciclo de vida

| Comando | Efeito |
| --- | --- |
| docker compose logs --tail=100 | Consulta mensagens recentes; logs -f acompanha novas mensagens. |
| docker compose exec api COMANDO | Executa um comando dentro do container ativo da API. |
| docker compose stop / start | Para ou inicia os containers existentes. |
| docker compose down | Remove containers e rede; preserva o volume nomeado. |
| docker compose down --volumes | Remove também os dados do volume; usado somente para descarte. |

## 6. Método de validação

O script scripts/testar.py cria um projeto Compose temporário com nome exclusivo e escolhe uma porta local livre. O fluxo valida o YAML com docker compose config, constrói a imagem, inicia os serviços com --wait e realiza requisições HTTP reais. As capturas são obtidas no Chromium conectado à aplicação em execução.

Depois da inserção, a consulta pela API é comparada com GET executado por redis-cli. A API também resolve o nome redis, executa PING e consulta o valor. Em seguida, são verificados erros de entrada, exclusão e o comportamento durante uma parada controlada do banco. O teste reinicia o Redis e exige a recuperação do HTTP 200.

A etapa de persistência registra os IDs dos containers, executa down sem --volumes, comprova que os containers desapareceram e que o volume existe, executa up e compara os novos IDs. Por fim, exige o mesmo valor e o mesmo nome de volume. O descarte com --volumes acontece somente após as evidências, no projeto temporário do teste.

```bash
python3 scripts/testar.py
# Para também gerar capturas, após instalar as ferramentas:
python scripts/testar.py --capturas
```

### Ambiente e rastreabilidade

| Campo | Valor observado |
| --- | --- |
| Início da execução | 01/12/2026 às 10:56:21 (America/Sao_Paulo, UTC-3) |
| Host | 28.0.4 / Ubuntu 24.04.5 LTS / x86_64 |
| Python da API | Python 3.13.18 |
| Redis | Redis server v=8.12.0 |
| Projeto temporário | pl-teste-1a04c6e9b4c1 |
| Commit dos fontes validados | 631e0a5156c34c23a9eab83e4e2bdf128c0f14bf |
| Resultado | 31/31 verificações aprovadas; limpeza concluída. |

[Abrir a execução registrada no GitHub Actions](https://github.com/Thallys-Lamounier/trabalho-final-da-disciplina-de-programacao-em-linux/actions/runs/46661550562)

O repositório é público e os fontes podem ser consultados sem autorização individual. O JSON completo, o log e os PNGs estão incluídos no ZIP, permitindo conferir os resultados sem depender da retenção temporária do artefato do GitHub.

## 7. Evidências do funcionamento

### 7.1. Consulta antes da recriação

Figura 1 - Captura real feita pelo Chromium/Playwright no runner Linux, após gravar e consultar a chave disciplina. A interface exibe HTTP 200 e PONG.

![Figura 1 - Captura real feita pelo Chromium/Playwright no runner Linux, após gravar e consultar a chave disciplina. A interface exibe HTTP 200 e PONG.](../evidencias/validacao-2026-12-01/01-antes.png)

A captura é obtida após o teste conferir a resposta HTTP. O campo de entrada mostra o valor usado na demonstração, enquanto o painel à direita contém o JSON retornado pela API. O mesmo valor foi lido diretamente no Redis, comprovando que a resposta corresponde ao banco.

```text
$ docker compose exec redis redis-cli GET pl:disciplina
Docker Compose com Redis: dado persistente

Conexão verificada de dentro do container api:
{
  "dns_redis": "172.18.0.2",
  "ping": true,
  "value": "Docker Compose com Redis: dado persistente"
}
```

O endereço IP registrado é dinâmico. A configuração não depende dele: a aplicação utiliza o nome redis, que é resolvido pela rede do Compose.

## 7.2. Persistência depois da recriação

Figura 2 - Nova consulta real após down e up. O valor armazenado continua disponível, embora os containers anteriores tenham sido removidos.

![Figura 2 - Nova consulta real após down e up. O valor armazenado continua disponível, embora os containers anteriores tenham sido removidos.](../evidencias/validacao-2026-12-01/02-depois.png)

| Serviço | ID antes (12 caracteres) | ID depois (12 caracteres) |
| --- | --- | --- |
| api | 9b8bd38e9459 | a4aec9a52cf6 |
| redis | f0623aa46484 | 278fff2c270f |

Os IDs completos estão no arquivo resultado.json. A mudança de ambos os IDs, junto com a etapa que confirma a ausência dos containers entre down e up, demonstra uma recriação efetiva. O nome do volume antes e depois permanece:

```text
pl-teste-1a04c6e9b4c1_redis_data
```

A captura sozinha não comprovaria persistência. A conclusão se apoia também na comparação programática dos IDs, na inspeção do volume e na igualdade do valor retornado após a nova inicialização. O log registra a presença dos arquivos em /data/appendonlydir.

## 8. Resultado dos testes

Foram aprovadas 31 verificações. A tabela transcreve os nomes e resultados do arquivo resultado.json da execução identificada na seção 6.

| Nº | Verificação | Resultado |
| --- | --- | --- |
| 1 | Projeto de teste começa sem containers | PASS |
| 2 | Healthcheck HTTP confirma PONG | PASS |
| 3 | Inserção de valor Unicode | PASS |
| 4 | Consulta recupera valor gravado | PASS |
| 5 | Atualização de chave existente | PASS |
| 6 | Redis CLI confirma o dado da API | PASS |
| 7 | API se comunica com Redis pelo DNS interno | PASS |
| 8 | AOF está habilitado | PASS |
| 9 | Interface sem rolagem horizontal: 01-antes.png | PASS |
| 10 | Chave ausente retorna 404 | PASS |
| 11 | Chave inválida retorna 400 | PASS |
| 12 | JSON malformado retorna 400 | PASS |
| 13 | Objeto sem valor retorna 400 | PASS |
| 14 | Valor numérico retorna 400 | PASS |
| 15 | Valor acima de 4096 caracteres retorna 400 | PASS |
| 16 | Corpo acima de 32 KiB retorna 413 | PASS |
| 17 | Método não permitido retorna 405 | PASS |
| 18 | String vazia pode ser armazenada | PASS |
| 19 | String vazia não é confundida com ausência | PASS |
| 20 | Exclusão retorna 204 | PASS |
| 21 | Chave excluída retorna 404 | PASS |
| 22 | Excluir chave ausente retorna 404 | PASS |
| 23 | Health retorna 503 com Redis parado | PASS |
| 24 | Consulta retorna 503 com Redis parado | PASS |
| 25 | API recupera conexão após retorno do Redis | PASS |
| 26 | Containers foram removidos | PASS |
| 27 | Container api foi efetivamente recriado | PASS |
| 28 | Container redis foi efetivamente recriado | PASS |
| 29 | Valor persiste após recriação completa | PASS |
| 30 | Mesmo volume reutilizado | PASS |
| 31 | Interface sem rolagem horizontal: 02-depois.png | PASS |

Os testes de largura usam viewport de 390 pixels. O PNG 03-mobile.png complementa as duas capturas inseridas no relatório e está disponível na pasta de evidências.

## 9. Dificuldades e soluções

### Ambiente local sem Docker e WSL

Na preparação dos arquivos, o computador Windows não possuía Docker instalado nem uma distribuição Linux via WSL. A execução foi transferida para um runner Ubuntu 24.04 do GitHub Actions. O relatório identifica esse ambiente, e o workflow preserva os comandos e artefatos da execução. Isso permitiu verificar os serviços reais e registrar a origem dos resultados.

### Reprodução a partir do ZIP

A revisão do script identificou que a coleta do SHA dependia de um clone Git. O código foi ajustado para aceitar também uma pasta extraída do ZIP: o SHA é usado quando disponível e a ausência de metadados Git não impede os testes. As evidências de entrega continuam vinculadas ao commit executado no GitHub Actions.

### Falha controlada de comunicação

O teste interrompeu o Redis de forma deliberada. /health e a consulta de valores retornaram 503; após a retomada, a API voltou a responder 200. Essa é uma condição induzida pelo teste, e não um incidente externo. Timeouts e tratamento de RedisError evitam que a falha seja apresentada como uma consulta bem-sucedida ou como uma chave inexistente.

## 10. Conclusão e limites

O ambiente atendeu ao objetivo do tema: uma API Python armazenou e recuperou valores em um Redis real. O Compose reuniu construção, rede, portas, configuração, disponibilidade inicial e persistência. As evidências mostram comunicação entre serviços e recuperação do valor após recriar os dois containers, com o mesmo volume nomeado.

O foco é didático. A solução não oferece autenticação HTTP, TLS, alta disponibilidade ou backup. A API é publicada somente na interface local e o banco não publica porta, mas essas medidas não tornam o projeto pronto para produção. O teste de persistência envolve parada normal; não foi realizado teste de carga, corrupção de dados ou perda física do disco.

### 11. Referências

Enunciado fornecido pelo professor Tiago Alves de Oliveira: Trabalho Prático - Fundamentos de Docker e Serviços com Docker Compose, CEFET-MG, Divinópolis, entrega em 02/12/2026. Documentações consultadas em 01/12/2026:

[Docker - Instalação do Engine no Ubuntu](https://docs.docker.com/engine/install/ubuntu/)

[Docker - Modelo de aplicação Compose](https://docs.docker.com/compose/intro/compose-application-model/)

[Docker - Ordem de inicialização e healthchecks](https://docs.docker.com/compose/how-tos/startup-order/)

[Docker - Volumes](https://docs.docker.com/engine/storage/volumes/)

[Redis - Cliente redis-py](https://redis.io/docs/latest/develop/clients/redis-py/)

[Redis - Persistência AOF](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)

[Flask - Execução com Gunicorn](https://flask.palletsprojects.com/en/stable/deploying/gunicorn/)
