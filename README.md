# Trabalho final da disciplina de Programação em Linux

**CEFET-MG - Unidade de Divinópolis**  
**Curso:** Engenharia de Computação  
**Disciplina:** Programação Linux  
**Professor:** Tiago Alves de Oliveira  
**Entrega prevista no enunciado:** 02/12/2026

## Objetivo

Configurar e documentar um serviço com Docker e Docker Compose, demonstrando
execução, comunicação entre serviços e persistência dos dados quando aplicável.

## Situação do projeto

O repositório privado e a documentação comum aos temas estão preparados.
A implementação específica depende da confirmação do **serviço sorteado** e
dos **nomes dos integrantes**. Não há, nesta etapa, resultados de testes do
serviço nem relatório final de entrega.

## Documentação

- [Instalação do Docker e do Docker Compose no Ubuntu](docs/instalacao-ubuntu.md)
- [Requisitos e critérios de conclusão](docs/requisitos.md)

## Conceitos utilizados

Uma **imagem** reúne os arquivos e as dependências necessários à execução.
Um **container** é uma instância dessa imagem. O **Docker Engine** gerencia os
containers, e o **Docker Compose** descreve e executa os serviços de um projeto
a partir de um arquivo YAML.

Uma **rede** permite a comunicação entre os serviços pelo nome definido no
Compose. Uma **porta publicada** permite acessar um serviço a partir do host.
Um **volume** mantém dados fora da camada gravável do container. Um **bind mount**
expõe um arquivo ou diretório do host ao container. Variáveis de ambiente
permitem separar configurações do código.

## Entrega

A entrega prevista é um ZIP com o relatório técnico em PDF, o arquivo
`docker-compose.yml` comentado, os fontes, o Dockerfile quando aplicável,
este README e um `.env.example` quando necessário. Credenciais reais não
devem ser versionadas. Os comandos específicos de iniciar, testar, parar e
remover o serviço serão incluídos após a confirmação do tema.

## Referências

- [Docker Engine: instalação no Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Modelo de aplicação do Docker Compose](https://docs.docker.com/compose/intro/compose-application-model/)
- Enunciado fornecido pelo professor: *Trabalho Prático - Fundamentos de Docker e Serviços com Docker Compose*.
