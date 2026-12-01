# Requisitos do trabalho

O enunciado define **um serviço sorteado por dupla**. A relação abaixo serve
para identificar o tema; não significa que os dez serviços serão entregues.

| Tema | Serviço | Teste funcional exigido |
| --- | --- | --- |
| 1 | Nginx + site estático | Hospedar HTML e alterar o conteúdo por volume, sem reconstruir a imagem. |
| 2 | PostgreSQL + pgAdmin | Criar tabela, inserir registros e consultar pelo pgAdmin. |
| 3 | MySQL + Adminer | Criar banco e inserir, consultar e atualizar registros pelo Adminer. |
| 4 | MongoDB + Mongo Express | Criar coleção e inserir, consultar e atualizar documentos. |
| 5 | Redis + API Python | Armazenar e recuperar valores no Redis por uma API simples. |
| 6 | FastAPI + PostgreSQL | Cadastrar e consultar registros do PostgreSQL por uma API. |
| 7 | WordPress + MariaDB | Configurar site, publicar postagem e verificar persistência. |
| 8 | Gitea | Criar repositório e realizar clone, commit e push. |
| 9 | Prometheus + Grafana | Coletar métricas e criar dashboard com dois indicadores. |
| 10 | RabbitMQ + Python | Implementar produtor e consumidor e comprovar entrega de mensagens. |

## Critérios de conclusão

- [ ] Confirmar serviço sorteado e nomes dos integrantes.
- [x] Documentar a instalação do Docker e do Docker Compose no Ubuntu.
- [ ] Implementar o serviço e comentar cada linha funcional do `docker-compose.yml`.
- [ ] Explicar serviços, redes, volumes, portas e variáveis utilizados.
- [ ] Executar e registrar o teste funcional obrigatório.
- [ ] Registrar comunicação entre serviços, quando houver mais de um.
- [ ] Registrar persistência depois de recriar containers, quando aplicável.
- [ ] Incluir capturas reais do serviço funcionando.
- [ ] Descrever dificuldades realmente observadas e respectivas soluções.
- [ ] Documentar início, teste, parada e remoção do ambiente.
- [ ] Gerar e revisar o relatório técnico em PDF.
- [ ] Empacotar os arquivos em um único ZIP, sem credenciais reais.

## Evidências

Cada evidência deve identificar o comando ou ação realizada, o ambiente,
o resultado observado e sua relação com o requisito. Saídas esperadas devem
ser identificadas como expectativas, nunca apresentadas como testes executados.
Se a execução ocorrer em CI, registrar que foi realizada no GitHub Actions.

## Origem dos requisitos

Enunciado *Trabalho Prático - Fundamentos de Docker e Serviços com Docker Compose*,
fornecido pelo professor Tiago Alves de Oliveira, CEFET-MG, Divinópolis.
Entrega informada: 02/12/2026; valor: 30 pontos.
