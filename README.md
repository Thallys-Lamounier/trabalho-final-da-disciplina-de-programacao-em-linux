# Trabalho final da disciplina de Programação em Linux

**Tema 5: Redis + API Python**  
**Integrante:** THALLYS EDUARDO DIAS LAMOUNIER  
**Instituição:** CEFET-MG, Unidade de Divinópolis  
**Curso:** Engenharia de Computação  
**Professor:** Tiago Alves de Oliveira  
**Entrega:** 02/12/2026

Uma API HTTP para armazenar e recuperar valores no Redis. O projeto inclui
uma interface de demonstração, Docker Compose comentado linha a linha,
persistência em volume, testes de integração e documentação técnica.

**Validação:** 31/31 verificações aprovadas em Ubuntu 24.04 no
[GitHub Actions](https://github.com/Thallys-Lamounier/trabalho-final-da-disciplina-de-programacao-em-linux/actions/runs/46661550562).
As versões e os resultados observados estão nas [evidências](evidencias/README.md).

- [Projeto LaTeX para importar no Overleaf](entrega/relatorio-overleaf.zip)
- [Fonte principal editável em LaTeX](relatorio-overleaf/main.tex)
- [Relatório técnico em PDF, compilado do LaTeX](docs/relatorio.pdf)
- [Síntese textual em Markdown](docs/relatorio.md)
- [ZIP completo para entrega](entrega/trabalho-final-programacao-linux.zip)

## Arquitetura

```text
Navegador ou curl
       |
       | HTTP em 127.0.0.1:8000
       v
API Python (Flask + Gunicorn)  --- rede backend --->  Redis:6379
       container api                                  container redis
                                                            |
                                                            v
                                                   volume redis_data
                                                   persistência AOF
```

O Redis não publica porta no host. A API acessa `redis://redis:6379/0`
pelo DNS interno do Docker. O volume é independente do container.
As imagens de Python e Redis estão fixadas por digest e as dependências
da aplicação, por versão, para permitir reproduzir o ambiente.

## Pré-requisitos

- Linux com Docker Engine ativo e plugin Docker Compose com suporte a `up --wait`.
- Consulte o [roteiro de instalação no Ubuntu](docs/instalacao-ubuntu.md).
- Python 3.10 ou superior no host apenas para os testes automatizados.
- A API e o Redis executam dentro dos containers; não exigem Python ou Redis no host para uso manual.

No Windows, utilize um ambiente Linux com Docker, como WSL 2 devidamente
configurado. Os comandos de exemplo abaixo são para Bash.

## Iniciar

```bash
git clone https://github.com/Thallys-Lamounier/trabalho-final-da-disciplina-de-programacao-em-linux.git
cd trabalho-final-da-disciplina-de-programacao-em-linux
cp .env.example .env
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
```

O repositório é público e pode ser clonado sem autenticação.
Também é possível extrair o ZIP de entrega e executar os quatro últimos
comandos dentro da pasta extraída, sem usar Git.

Abra **[http://127.0.0.1:8000](http://127.0.0.1:8000)**. Salve uma chave e
clique em **Consultar**. Para trocar a porta, edite `API_PORT` no `.env` e
execute `docker compose up -d` novamente. O arquivo `.env` é ignorado pelo Git;
o exemplo não contém credenciais reais. A configuração padrão funciona
mesmo sem criar `.env`.

## Testar manualmente

Os comandos abaixo demonstram a resposta esperada; as saídas da execução
efetivamente realizada ficam em `evidencias/`.

```bash
# Saúde da API e comunicação com o Redis: HTTP 200 e PONG.
curl -i http://127.0.0.1:8000/health

# Armazenar um valor (PUT também atualiza uma chave existente).
curl -i -X PUT http://127.0.0.1:8000/api/valores/disciplina \
  -H 'Content-Type: application/json' \
  -d '{"valor":"Programação em Linux"}'

# Consultar pela API e conferir diretamente no Redis.
curl -i http://127.0.0.1:8000/api/valores/disciplina
docker compose exec redis redis-cli GET pl:disciplina

# Confirmar a conexão a partir do container da API.
docker compose exec api python -c 'from app import db; print(db.ping())'

# Atualizar o valor.
curl -i -X PUT http://127.0.0.1:8000/api/valores/disciplina \
  -H 'Content-Type: application/json' \
  -d '{"valor":"Docker Compose com Redis: dado persistente"}'
```

### Comprovar persistência

```bash
# Registre os IDs antes de remover os containers.
docker compose ps -q
docker compose down

# Recrie os containers sem apagar o volume.
docker compose up -d --wait
docker compose ps -q
curl -i http://127.0.0.1:8000/api/valores/disciplina
docker compose exec redis sh -c 'ls -l /data/appendonlydir'
```

Os IDs devem mudar e o valor atualizado deve permanecer. **Não use
`down --volumes` no teste de persistência**, pois essa opção apaga o volume.
AOF com `everysec` não é backup: em falha abrupta pode haver perda das escritas
mais recentes. O teste verifica recriação com parada normal dos containers.

### Excluir

```bash
curl -i -X DELETE http://127.0.0.1:8000/api/valores/disciplina
curl -i http://127.0.0.1:8000/api/valores/disciplina
```

A exclusão retorna HTTP 204; a consulta posterior retorna HTTP 404.

## Testes automatizados e capturas

```bash
python3 scripts/testar.py
```

O teste escolhe uma porta livre e um nome de projeto temporário exclusivo.
Ele constrói as imagens, verifica a API, consulta o Redis, simula a
indisponibilidade do banco e recria os containers para verificar persistência.
Ao terminar, remove **somente os containers, a rede e o volume desse projeto
temporário**. O ambiente iniciado manualmente não é removido.

As saídas ficam em `evidencias/ultima-execucao/resultado.json` e
`evidencias/ultima-execucao/execucao.log`. Essa pasta é ignorada pelo Git.
Um erro causa saída diferente de zero e resultado `failed`.

Para incluir capturas reais de navegador:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-tools.txt
python -m playwright install --with-deps chromium
python scripts/testar.py --capturas
```

O [workflow de validação](.github/workflows/validar.yml) executa esse mesmo
procedimento no Ubuntu 24.04 do GitHub Actions, com timeout de 15 minutos.
As evidências ficam no artefato `evidencias-linux`. A versão utilizada no
relatório é preservada no repositório, junto com os IDs dos containers,
versões do ambiente, SHA do commit e URL da execução.

## Contrato da API

| Método | Caminho | Resultado |
| --- | --- | --- |
| GET | `/health` | 200 com `status=ok` e `redis=PONG`; 503 se o Redis falhar. |
| PUT | `/api/valores/<chave>` | 200 com a chave e o valor criados ou substituídos. |
| GET | `/api/valores/<chave>` | 200 com o valor; 404 se não existir. |
| DELETE | `/api/valores/<chave>` | 204 sem corpo; 404 se não existir. |

O corpo de PUT deve ser um objeto JSON contendo apenas `valor`, do tipo texto,
com até 4096 caracteres. Texto vazio é permitido. A chave aceita de 1 a 64
letras ASCII, números, `_` e `-`. Os dados usam o prefixo `pl:` no Redis.
Entradas inválidas retornam 400; corpos maiores que 32 KiB, 413; métodos não
permitidos, 405. Erros são retornados em JSON.

## Inspecionar, parar e remover

```bash
docker compose logs --tail=100
docker compose logs -f api
docker compose stop
docker compose start
docker compose down
```

`Ctrl+C` encerra o acompanhamento de logs. `stop` mantém os containers;
`start` os reutiliza. `down` remove containers e rede, preservando o volume
nomeado. Para descartar também **todos os dados deste projeto**, execute:

```bash
docker compose down --volumes
```

## Estrutura e relatório

```text
api/                         Código Python, interface HTML, CSS e JavaScript
docker-compose.yml           Serviços e comentários linha a linha
Dockerfile                   Imagem da API, executada sem root
.env.example                 Porta externa de exemplo
requirements.txt             Dependências da aplicação fixadas
requirements-tools.txt       Ferramentas opcionais de capturas e relatório
scripts/testar.py             Teste real e coleta de evidências
scripts/gerar_relatorio.py    Compilação do relatório LaTeX
scripts/empacotar.py          ZIP sem .env, .git e arquivos temporários
relatorio-overleaf/           Fonte LaTeX, figuras e apêndices
docs/                        Instalação, PDF compilado e requisitos
evidencias/                   Resultado preservado da validação em Linux
entrega/                     ZIP final para envio
```

Para gerar novamente o relatório a partir das evidências preservadas e montar
o ZIP, com Tectonic ou latexmk/XeLaTeX instalado para a compilação local:

```bash
python scripts/gerar_relatorio.py
python scripts/empacotar.py
```

O texto completo e editável fica em `relatorio-overleaf/main.tex`. O script
compila esse arquivo com Tectonic ou latexmk/XeLaTeX e atualiza o PDF.
A versão Markdown é uma síntese anterior, preservada como leitura complementar. O empacotador inclui um manifesto SHA-256
dos arquivos, verifica a integridade do ZIP e gera seu checksum externo.

## Limites do ambiente

Este é um laboratório local: não há autenticação HTTP, TLS, replicação ou
backup. A publicação em `127.0.0.1` restringe o acesso remoto, e o Redis não
publica porta, mas isso não representa uma solução completa para produção.
Os testes registram o comportamento observado; não medem capacidade de carga
nem garantem recuperação após perda do disco do host.

## Referências

- [Instalação do Docker no Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Modelo de aplicação Compose](https://docs.docker.com/compose/intro/compose-application-model/)
- [Ordem de inicialização e healthchecks](https://docs.docker.com/compose/how-tos/startup-order/)
- [Volumes Docker](https://docs.docker.com/engine/storage/volumes/)
- [Cliente Redis para Python](https://redis.io/docs/latest/develop/clients/redis-py/)
- [Persistência Redis](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)
- [Flask e Gunicorn](https://flask.palletsprojects.com/en/stable/deploying/gunicorn/)

O tema foi escolhido entre as opções do enunciado, com autorização do integrante.

## Editar no Overleaf

1. Baixe `entrega/relatorio-overleaf.zip`.
2. No Overleaf, escolha **New project → Existing project (.zip)** e importe o arquivo.
3. Selecione **XeLaTeX** como compilador e **main.tex** como documento principal.
4. Clique em **Recompile**. O projeto inclui as figuras e os códigos citados.

O ZIP coloca `main.tex` na raiz e não depende de caminhos do computador.
O PDF entregue foi compilado a partir desse projeto LaTeX. A validação local
utiliza Tectonic, que emprega o mecanismo XeTeX; o projeto não foi enviado
automaticamente para uma conta do Overleaf.
