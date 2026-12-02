# Trabalho final de Programação em Linux

**Redis + API Python · Tema 5**

THALLYS EDUARDO DIAS LAMOUNIER  
Engenharia de Computação · CEFET-MG, Divinópolis  
Professor: Tiago Alves de Oliveira · Entrega: 02/12/2026

API para armazenar e consultar valores no Redis, com interface de demonstração,
Docker Compose e persistência dos dados em volume.

## Entrega e documentação

| Arquivo | Conteúdo |
| --- | --- |
| [Relatório em PDF](docs/relatorio.pdf) | Texto final com explicações e evidências. |
| [Projeto para Overleaf](entrega/relatorio-overleaf.zip) | ZIP para importar e editar com XeLaTeX. |
| [Entrega completa](entrega/trabalho-final-programacao-linux.zip) | Relatório, código, configurações e evidências. |
| [Guia de uso](docs/guia-de-uso.md) | Arquitetura, API, testes e comandos detalhados. |
| [Instalação no Ubuntu](docs/instalacao-ubuntu.md) | Preparação do Docker e do Compose. |
| [Evidências dos testes](evidencias/README.md) | Resultados, capturas e logs. |

## Início rápido

Com Docker e Docker Compose instalados, execute:

```bash
git clone https://github.com/Thallys-Lamounier/trabalho-final-da-disciplina-de-programacao-em-linux.git
cd trabalho-final-da-disciplina-de-programacao-em-linux
cp .env.example .env
docker compose up -d --build --wait
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000). Use os botões para salvar,
consultar e excluir valores. A porta pode ser alterada por `API_PORT` no `.env`.

```bash
docker compose ps                   # Estado dos serviços
docker compose logs --tail=100      # Logs recentes
docker compose stop                 # Parar sem remover
docker compose start                # Retomar os containers
docker compose down                 # Remover containers, preservando os dados
```

Para descartar também os dados do projeto: `docker compose down --volumes`.

## Testes

```bash
python3 scripts/testar.py
```

O teste cria seu próprio ambiente temporário e o remove ao terminar.
As instruções para capturas de navegador estão no [guia de uso](docs/guia-de-uso.md#testes-automatizados-e-capturas).

A execução documentada aprovou **31/31 verificações**, incluindo a persistência
após recriar os containers. [Consultar execução no GitHub Actions](https://github.com/Thallys-Lamounier/trabalho-final-da-disciplina-de-programacao-em-linux/actions/runs/46661550562).

## Organização

```text
api/                     Aplicação Python e interface
  static/                CSS e JavaScript
  templates/             Página HTML
docs/                    Guia, instalação e relatório PDF
  overleaf/              Fonte LaTeX e figuras do relatório
evidencias/              Registros da validação em Linux
entrega/                 ZIPs prontos para baixar
scripts/                 Testes, compilação e empacotamento
.github/workflows/       Validação automatizada
Dockerfile               Construção da imagem da API
docker-compose.yml       Serviços Redis e API
.env.example             Configuração de exemplo
requirements.txt         Dependências da aplicação
requirements-tools.txt   Ferramenta opcional de captura
```

## Editar e gerar o relatório

No Overleaf, importe o ZIP do projeto e selecione **XeLaTeX**, com `main.tex`
como arquivo principal. O fonte também está em [docs/overleaf/main.tex](docs/overleaf/main.tex).

Para compilar localmente, instale Tectonic ou latexmk/XeLaTeX. Execute na raiz:

```bash
python scripts/gerar_relatorio.py
python scripts/empacotar.py
```

O primeiro comando atualiza o PDF em `docs/`; o segundo atualiza os arquivos
em `entrega/`, incluindo o manifesto de integridade do ZIP completo.
