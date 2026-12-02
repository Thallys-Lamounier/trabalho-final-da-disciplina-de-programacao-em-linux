# Conferência dos requisitos da entrega

**Tema escolhido:** 5 - Redis + API Python.  
**Integrante informado:** THALLYS EDUARDO DIAS LAMOUNIER.

| Requisito do enunciado | Implementação e evidência |
| --- | --- |
| Identificar integrante e serviço | Capa do relatório e início do README. |
| Explicar o serviço e suas aplicações | Relatório, seções 1 e 2. |
| Documentar instalação do Docker e Compose | `docs/instalacao-ubuntu.md` e relatório, seção 3. |
| Comentar o Compose linha a linha | `docker-compose.yml` e relatório, seção 4. |
| Armazenar e recuperar valores no Redis por API Python | `api/app.py`; testes de inserção, consulta e verificação por redis-cli. |
| Documentar comandos de execução e testes | README e relatório, seções 5 e 6. |
| Registrar o serviço funcionando | Capturas reais `01-antes.png`, `02-depois.png` e `03-mobile.png`. |
| Comprovar comunicação entre serviços | PING e GET de dentro da API, DNS interno e leitura por redis-cli. |
| Comprovar persistência depois da recriação | IDs diferentes dos dois containers, mesmo volume e mesmo valor consultado. |
| Explicar dificuldades e soluções | Relatório LaTeX, seção 13. |
| Indicar referências | README e relatório LaTeX, seção 15. |
| Fornecer Dockerfile e código-fonte | `Dockerfile`, `api/`, `requirements.txt`. |
| Fornecer configuração sem credenciais reais | `.env.example`; `.env` excluído do Git e do ZIP. |
| Entregar um único ZIP com PDF e arquivos | `entrega/trabalho-final-programacao-linux.zip`. |

## Resultado observado

31 de 31 verificações aprovadas na execução
[46661550562 do GitHub Actions](https://github.com/Thallys-Lamounier/trabalho-final-da-disciplina-de-programacao-em-linux/actions/runs/46661550562),
com fontes no commit `631e0a5156c34c23a9eab83e4e2bdf128c0f14bf`.
Os arquivos de documentação e entrega foram acrescentados após essa validação;
os arquivos da aplicação, Compose, Dockerfile, dependências e teste funcional
correspondem à versão validada.

## Escopo da validação

A execução real ocorreu em Linux no GitHub Actions. No computador Windows
utilizado para preparar o projeto, Docker e WSL não estavam instalados.
O roteiro para Ubuntu é fornecido para reprodução. A persistência foi
verificada com parada normal e recriação dos containers; não foi realizado
teste de perda de disco, carga elevada ou recuperação de backup.

## Origem

Enunciado fornecido: *Trabalho Prático - Fundamentos de Docker e Serviços com
Docker Compose*, professor Tiago Alves de Oliveira, CEFET-MG, Divinópolis.
Entrega informada: 02/12/2026; valor: 30 pontos.

## Relatório em LaTeX e acesso público

O repositório foi tornado público. O relatório completo é editado em
`relatorio-overleaf/main.tex`; o PDF é compilado desse arquivo.
`entrega/relatorio-overleaf.zip` contém um projeto independente para importar
no Overleaf usando XeLaTeX. A ampliação textual e os apêndices preservam
as evidências históricas de 31/31 verificações da aplicação.
