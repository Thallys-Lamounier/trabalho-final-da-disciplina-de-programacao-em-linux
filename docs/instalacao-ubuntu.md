# Instalação no Ubuntu

Roteiro destinado a uma instalação limpa do Ubuntu 24.04 LTS, conforme o
enunciado. Os comandos são executados em um terminal **Linux**, não no
PowerShell. Em uma máquina com Docker ou containerd já instalado, confira
primeiro os conflitos e orientações da [documentação oficial](https://docs.docker.com/engine/install/ubuntu/).

## 1. Preparar o repositório oficial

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
```

`ca-certificates` e `curl` permitem acessar o repositório por HTTPS.
A chave em `/etc/apt/keyrings/docker.asc` permite ao APT conferir a assinatura
dos pacotes. O arquivo `docker.sources` seleciona a distribuição e a
arquitetura da máquina.

## 2. Instalar o Engine e os plugins

```bash
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin
```

O pacote `docker-ce` fornece o Engine; `docker-ce-cli`, o cliente de terminal;
`containerd.io`, o runtime; e os dois plugins disponibilizam Buildx e Compose.
Este trabalho utiliza o comando `docker compose`, com espaço.

## 3. Verificar a instalação

```bash
docker --version
docker compose version
sudo systemctl status docker --no-pager
sudo docker run --rm hello-world
```

Se o serviço não estiver ativo, execute `sudo systemctl start docker` e repita
a verificação. O container `hello-world` imprime uma mensagem de confirmação
e termina; `--rm` remove esse container após sua execução.

Registre a saída real dos comandos. Versões e mensagens mostradas como exemplos
em tutoriais não substituem evidências do ambiente utilizado.

## 4. Uso do Docker sem sudo (opcional)

O grupo `docker` concede privilégios equivalentes aos de administrador.
Em máquinas compartilhadas, mantenha o uso de `sudo` ou siga a orientação
do responsável pelo ambiente. Se a inclusão for apropriada:

```bash
sudo usermod -aG docker "$USER"
newgrp docker
docker run --rm hello-world
```

Sem essa configuração, acrescente `sudo` aos comandos Docker do projeto.

## 5. Comandos do ciclo de vida

Execute estes comandos dentro do diretório que contém o `docker-compose.yml`,
depois de configurar o serviço escolhido:

| Comando | Finalidade |
| --- | --- |
| `docker compose config --quiet` | Validar a configuração e suas variáveis. |
| `docker compose up -d` | Criar e iniciar os serviços em segundo plano. |
| `docker compose ps` | Consultar o estado dos containers do projeto. |
| `docker compose logs --tail=100` | Consultar as últimas mensagens dos serviços. |
| `docker compose exec SERVICO COMANDO` | Executar um comando em um serviço ativo; substituir os dois argumentos. |
| `docker compose stop` | Parar os containers sem removê-los. |
| `docker compose start` | Iniciar novamente os containers já criados. |
| `docker compose down` | Remover os containers e a rede do projeto, preservando volumes nomeados. |
| `docker compose down --volumes` | Remover também os volumes e seus dados; usar apenas para descartar o ambiente. |

Para verificar persistência, registre um dado, execute `docker compose down`,
suba novamente com `docker compose up -d` e consulte o mesmo dado. Não use
`--volumes` nesse teste. A prova deve comparar a identidade dos containers
antes e depois para demonstrar que foram recriados.

## Fonte

[Docker Docs - Install Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/).
Consulta: 01/12/2026. O roteiro de instalação também consta do enunciado fornecido.
