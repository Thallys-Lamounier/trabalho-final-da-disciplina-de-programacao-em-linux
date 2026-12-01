"""Gera PDF e Markdown com texto técnico e evidências de uma execução real."""

import argparse
from datetime import datetime, timedelta, timezone
from html import escape
import json
from pathlib import Path
import re
import textwrap

import reportlab
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
AUTHOR = "THALLYS EDUARDO DIAS LAMOUNIER"
REPO = "https://github.com/Thallys-Lamounier/trabalho-final-da-disciplina-de-programacao-em-linux"
INK = colors.HexColor("#173047")
TEAL = colors.HexColor("#12665a")
GRAY = colors.HexColor("#536b7c")
LIGHT = colors.HexColor("#eef4f7")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidencias", type=Path, default=ROOT / "evidencias" / "validacao-2026-12-01")
    args = parser.parse_args()
    evidence = args.evidencias.resolve()
    result = json.loads((evidence / "resultado.json").read_text(encoding="utf-8"))
    if result["status"] != "passed" or not all(x["passed"] for x in result["checks"]):
        raise SystemExit("O relatório final exige uma execução aprovada e evidências reais.")
    if result.get("cleanup") != "completed":
        raise SystemExit("A execução não registrou a limpeza do projeto de teste.")
    for name in ("01-antes.png", "02-depois.png", "execucao.log"):
        if not (evidence / name).is_file():
            raise SystemExit("Evidência ausente: " + name)
    if not re.fullmatch(r"[a-f0-9]{40}", result["commit"]):
        raise SystemExit("A evidência final deve registrar o commit validado.")

    font_dir = Path(reportlab.__file__).parent / "fonts"
    for name, filename in (("Vera", "Vera.ttf"), ("VeraBold", "VeraBd.ttf")):
        pdfmetrics.registerFont(TTFont(name, str(font_dir / filename)))
    styles = {
        "body": ParagraphStyle("body", fontName="Vera", fontSize=9.4, leading=14, textColor=INK, spaceAfter=9),
        "h1": ParagraphStyle("h1", fontName="VeraBold", fontSize=17, leading=22, textColor=INK, spaceAfter=16),
        "h2": ParagraphStyle("h2", fontName="VeraBold", fontSize=11.3, leading=16, textColor=TEAL, spaceBefore=11, spaceAfter=8),
        "small": ParagraphStyle("small", fontName="Vera", fontSize=8, leading=11.4, textColor=INK, spaceAfter=6),
        "caption": ParagraphStyle("caption", fontName="Vera", fontSize=8, leading=11.5, textColor=GRAY, spaceBefore=8, spaceAfter=12),
        "code": ParagraphStyle("code", fontName="Courier", fontSize=8, leading=10.7, textColor=INK, backColor=LIGHT, borderPadding=10, spaceBefore=7, spaceAfter=12),
        "cover": ParagraphStyle("cover", fontName="VeraBold", fontSize=29, leading=37, textColor=INK, spaceAfter=20),
        "institution": ParagraphStyle("institution", fontName="VeraBold", fontSize=10.5, leading=16, textColor=GRAY, spaceAfter=20),
    }
    story, markdown = [], []
    width = A4[0] - 88

    def paragraph(text, style="body"):
        story.append(Paragraph(escape(text).replace("\n", "<br/>"), styles[style]))
        markdown.append(text + "\n")

    def heading(text, level=1):
        story.append(Paragraph(escape(text), styles["h1" if level == 1 else "h2"]))
        markdown.append("#" * (level + 1) + " " + text + "\n")

    def page():
        story.append(PageBreak())

    def code(text, language="text", numbered=False, line_start=1):
        raw = text.strip("\n")
        lines = []
        for index, line in enumerate(raw.splitlines(), line_start):
            printed = f"{index:02d} | {line}" if numbered else line
            chunks = textwrap.wrap(printed.expandtabs(4), width=100, replace_whitespace=False,
                                   drop_whitespace=False, subsequent_indent="     ") or [""]
            lines.extend(chunks)
        story.append(Preformatted("\n".join(lines), styles["code"]))
        markdown.append(f"```{language}\n{raw}\n```\n")

    def table(headers, rows, widths=None):
        data = [[Paragraph(escape(str(v)), styles["small"]) for v in headers]]
        data += [[Paragraph(escape(str(v)), styles["small"]) for v in row] for row in rows]
        grid = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
        grid.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dcebe8")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f8fa")]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LINEBELOW", (0, 0), (-1, 0), .6, colors.HexColor("#b6d0c9")),
        ]))
        story.extend([grid, Spacer(1, 10)])
        markdown.append("| " + " | ".join(headers) + " |\n| " + " | ".join("---" for _ in headers) + " |")
        markdown.extend("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in row) + " |" for row in rows)
        markdown.append("")

    def figure(filename, caption):
        path = evidence / filename
        img = Image(str(path))
        img.drawHeight = img.imageHeight * width / img.imageWidth
        img.drawWidth = width
        story.append(img)
        paragraph(caption, "caption")
        relative = "../" + path.relative_to(ROOT).as_posix()
        markdown.append(f"![{caption}]({relative})\n")

    def link(title, url):
        story.append(Paragraph(f'<link href="{escape(url, quote=True)}" color="#12665a">{escape(title)}</link>', styles["small"]))
        markdown.append(f"[{title}]({url})\n")

    # Capa.
    story.append(Spacer(1, 45))
    paragraph("CENTRO FEDERAL DE EDUCAÇÃO TECNOLÓGICA DE MINAS GERAIS\nUnidade de Divinópolis", "institution")
    paragraph("Engenharia de Computação | Programação Linux", "body")
    story.append(Spacer(1, 60))
    paragraph("Trabalho final\nRedis + API Python", "cover")
    paragraph("Fundamentos de Docker e serviços com Docker Compose", "h2")
    paragraph("Tema 5 - armazenamento, consulta e persistência de valores", "body")
    story.append(Spacer(1, 45))
    paragraph(AUTHOR, "institution")
    paragraph("Professor: Tiago Alves de Oliveira")
    paragraph("Divinópolis, 1 de dezembro de 2026")
    paragraph("Data de entrega: 2 de dezembro de 2026")
    story.append(Spacer(1, 30))
    paragraph(f"Validação registrada: {result['passed_checks']}/{len(result['checks'])} verificações aprovadas em Linux, com evidências de comunicação e persistência.", "body")
    markdown.insert(0, "# Trabalho final da disciplina de Programação em Linux\n")

    page()
    heading("1. Objetivo e fundamentos")
    paragraph("O trabalho implementa um ambiente reprodutível com Docker Compose para armazenar e consultar valores por uma API Python integrada ao Redis. O tema 5 foi escolhido entre os serviços disponíveis no enunciado. Além do requisito funcional principal, a solução demonstra atualização, exclusão, tratamento de erros, comunicação entre containers e persistência após sua recriação.")
    paragraph("Redis é um servidor de estruturas de dados que mantém o conjunto de trabalho em memória e pode registrar alterações em disco. É utilizado, por exemplo, em cache, sessões e contadores. Neste projeto, cada registro é um par chave/valor do tipo texto. A chave recebida pela API ganha o prefixo pl:, permitindo identificar os dados do laboratório.")
    paragraph("Flask recebe as requisições HTTP e define as rotas. A biblioteca redis-py envia os comandos PING, SET, GET e DEL ao Redis. Gunicorn executa a aplicação em processos de trabalho no container Linux. A interface HTML serve como cliente da mesma API; ela não armazena os valores em variáveis persistentes do navegador.")
    heading("2. Arquitetura e decisões", 1)
    code("Cliente HTTP / navegador\n        | 127.0.0.1:8000\n        v\n[api: Flask + Gunicorn] -- rede backend / DNS redis --> [redis:6379]\n                                                             |\n                                                             v\n                                                    [volume redis_data]")
    table(["Elemento", "Papel e configuração"], [
        ["Container api", "Código Python, Gunicorn com dois workers, porta interna 8000 e usuário sem privilégios de root."],
        ["Container redis", "Servidor Redis com AOF habilitado; porta 6379 acessível pela rede do projeto, sem publicação no host."],
        ["Rede backend", "Rede bridge criada pelo Compose. A API resolve o nome redis por DNS interno."],
        ["Volume redis_data", "Montado em /data. Permanece após docker compose down e é reutilizado na nova criação."],
        ["Variáveis", "REDIS_URL indica o banco lógico zero. API_PORT controla somente a porta externa, com padrão 8000."],
    ], [105, width - 105])
    paragraph("As imagens oficiais estão fixadas por digest e os pacotes Python por versão. Isso evita que uma alteração futura de uma tag modifique silenciosamente o ambiente validado. Os healthchecks distinguem um processo iniciado de um serviço pronto para uso.", "small")

    page()
    heading("3. Instalação do Docker e Compose")
    paragraph("Roteiro para uma instalação limpa do Ubuntu 24.04 LTS. Em uma máquina com Docker ou containerd já instalado, é necessário conferir possíveis conflitos antes de alterar pacotes. Os comandos seguem o enunciado e a documentação oficial do Docker.")
    code('''sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg \\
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
sudo apt install docker-ce docker-ce-cli containerd.io \\
  docker-buildx-plugin docker-compose-plugin
docker --version
docker compose version
sudo systemctl status docker --no-pager
sudo docker run --rm hello-world''', "bash")
    paragraph("A chave GPG permite conferir a assinatura dos pacotes. O arquivo docker.sources configura o repositório oficial para a versão e a arquitetura da máquina. O Engine gerencia os containers; o plugin Compose interpreta a definição dos serviços. Se o daemon estiver parado, use sudo systemctl start docker.")
    heading("Permissões e ambiente efetivamente utilizado", 2)
    paragraph("É possível manter sudo nos comandos Docker. A inclusão no grupo docker é opcional e concede privilégios equivalentes aos de administrador. Em uma máquina apropriada para isso, os comandos são:")
    code('sudo usermod -aG docker "$USER"\nnewgrp docker', "bash")
    paragraph("A validação deste trabalho ocorreu no Ubuntu do GitHub Actions, onde o Docker já estava instalado. Foram consultadas as versões e executado o container hello-world. O roteiro acima é a instrução de reprodução em uma instalação limpa, e não um registro de instalação manual no computador Windows utilizado para preparar os arquivos.")
    code(result["docker_version"] + "\n" + result["compose_version"] + "\nServidor: " + result["docker_server"])

    page()
    heading("4. Docker Compose comentado")
    paragraph("O arquivo docker-compose.yml abaixo é o mesmo utilizado nos testes. Cada linha funcional possui um comentário. A numeração serve apenas à leitura no relatório; o arquivo executável no repositório não contém essa numeração.")
    compose_text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    redis_part, api_part = compose_text.split("  api: #", 1)
    heading("4.1. Projeto, Redis e persistência", 2)
    code(redis_part, "yaml", numbered=True)
    paragraph("O volume mantém os arquivos do Redis fora da camada gravável do container. O comando redis-server habilita AOF: as operações de escrita passam a compor um registro que permite recuperar o estado. A política everysec sincroniza esse registro periodicamente, mas não substitui backup e pode perder aproximadamente um segundo de dados em uma falha abrupta.")
    paragraph("Neste trabalho, a evidência de persistência usa parada normal e recriação dos containers. Ela não demonstra recuperação após corrupção do volume ou perda do disco. O serviço redis não possui uma seção ports, evitando publicação da porta do banco no host.")

    page()
    heading("4.2. API, rede e volume")
    code("  api: #" + api_part, "yaml", numbered=True, line_start=len(redis_part.splitlines()) + 1)
    paragraph("A publicação 127.0.0.1:${API_PORT:-8000}:8000 limita a escuta do host à interface local. Dentro do container, Gunicorn escuta em 0.0.0.0:8000 para que o encaminhamento de porta alcance o processo. A URL do Redis usa redis, e não localhost: localhost dentro da API apontaria para o próprio container.")
    paragraph("depends_on com service_healthy aguarda o PING do Redis antes de iniciar a API. O healthcheck da API chama /health, que também consulta o banco. A política restart recupera processos encerrados; por si só, ela não reinicia um container apenas porque seu healthcheck ficou unhealthy.", "small")
    heading("Imagem e configuração", 2)
    paragraph("O Dockerfile copia requirements.txt, instala versões fixadas, copia o código e muda para o usuário appuser (UID 10001). A execução é feita por Gunicorn, sem usar o servidor de desenvolvimento do Flask. .dockerignore limita o contexto de construção aos arquivos necessários. .env.example contém apenas API_PORT=8000; não há credenciais reais no projeto.")

    page()
    heading("5. Execução e contrato HTTP")
    code('''cp .env.example .env
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
curl -i http://127.0.0.1:8000/health
curl -i -X PUT http://127.0.0.1:8000/api/valores/disciplina \\
  -H 'Content-Type: application/json' \\
  -d '{"valor":"Programação em Linux"}'
curl -i http://127.0.0.1:8000/api/valores/disciplina
docker compose exec redis redis-cli GET pl:disciplina''', "bash")
    paragraph("A interface de demonstração está em http://127.0.0.1:8000. O botão Salvar valor executa PUT; Consultar executa GET; Excluir executa DELETE. Caso API_PORT seja alterada, a URL do cliente também deve usar a nova porta.")
    table(["Operação", "Resposta"], [
        ["GET /health", "200 com status ok e Redis PONG; 503 quando o banco está indisponível."],
        ["PUT /api/valores/<chave>", "200 após criar ou substituir o valor de uma chave."],
        ["GET /api/valores/<chave>", "200 com chave e valor; 404 se a chave não existe."],
        ["DELETE /api/valores/<chave>", "204 sem corpo; 404 para chave inexistente."],
    ], [190, width - 190])
    paragraph("PUT recebe um objeto JSON apenas com o campo valor, do tipo texto, com no máximo 4096 caracteres. Strings vazias são válidas. A chave admite até 64 letras ASCII, números, hífen e sublinhado. Requisições inválidas retornam 400; corpos acima de 32 KiB, 413; métodos não permitidos, 405. Exceções de comunicação com o Redis são convertidas em HTTP 503.")
    heading("Ciclo de vida", 2)
    table(["Comando", "Efeito"], [
        ["docker compose logs --tail=100", "Consulta mensagens recentes; logs -f acompanha novas mensagens."],
        ["docker compose exec api COMANDO", "Executa um comando dentro do container ativo da API."],
        ["docker compose stop / start", "Para ou inicia os containers existentes."],
        ["docker compose down", "Remove containers e rede; preserva o volume nomeado."],
        ["docker compose down --volumes", "Remove também os dados do volume; usado somente para descarte."],
    ], [215, width - 215])

    page()
    heading("6. Método de validação")
    paragraph("O script scripts/testar.py cria um projeto Compose temporário com nome exclusivo e escolhe uma porta local livre. O fluxo valida o YAML com docker compose config, constrói a imagem, inicia os serviços com --wait e realiza requisições HTTP reais. As capturas são obtidas no Chromium conectado à aplicação em execução.")
    paragraph("Depois da inserção, a consulta pela API é comparada com GET executado por redis-cli. A API também resolve o nome redis, executa PING e consulta o valor. Em seguida, são verificados erros de entrada, exclusão e o comportamento durante uma parada controlada do banco. O teste reinicia o Redis e exige a recuperação do HTTP 200.")
    paragraph("A etapa de persistência registra os IDs dos containers, executa down sem --volumes, comprova que os containers desapareceram e que o volume existe, executa up e compara os novos IDs. Por fim, exige o mesmo valor e o mesmo nome de volume. O descarte com --volumes acontece somente após as evidências, no projeto temporário do teste.")
    code("python3 scripts/testar.py\n# Para também gerar capturas, após instalar as ferramentas:\npython scripts/testar.py --capturas", "bash")
    heading("Ambiente e rastreabilidade", 2)
    local_time = datetime.fromisoformat(result["started_at_utc"]).astimezone(timezone(timedelta(hours=-3)))
    table(["Campo", "Valor observado"], [
        ["Início da execução", local_time.strftime("%d/%m/%Y às %H:%M:%S (America/Sao_Paulo, UTC-3)")],
        ["Host", result["docker_server"]],
        ["Python da API", result["python_version"]],
        ["Redis", result["redis_version"].split(" sha=")[0]],
        ["Projeto temporário", result["project"]],
        ["Commit dos fontes validados", result["commit"]],
        ["Resultado", f"{result['passed_checks']}/{len(result['checks'])} verificações aprovadas; limpeza concluída."],
    ], [140, width - 140])
    link("Abrir a execução registrada no GitHub Actions", result["run_url"])
    paragraph("O repositório é privado; o link exige acesso autorizado. O JSON completo, o log e os PNGs estão incluídos no ZIP, permitindo conferir os resultados sem depender da retenção temporária do artefato do GitHub.", "small")

    page()
    heading("7. Evidências do funcionamento")
    heading("7.1. Consulta antes da recriação", 2)
    figure("01-antes.png", "Figura 1 - Captura real feita pelo Chromium/Playwright no runner Linux, após gravar e consultar a chave disciplina. A interface exibe HTTP 200 e PONG.")
    paragraph("A captura é obtida após o teste conferir a resposta HTTP. O campo de entrada mostra o valor usado na demonstração, enquanto o painel à direita contém o JSON retornado pela API. O mesmo valor foi lido diretamente no Redis, comprovando que a resposta corresponde ao banco.")
    code("$ docker compose exec redis redis-cli GET pl:disciplina\n" + result["communication"]["value"] + "\n\nConexão verificada de dentro do container api:\n" + json.dumps(result["communication"], ensure_ascii=False, indent=2))
    paragraph("O endereço IP registrado é dinâmico. A configuração não depende dele: a aplicação utiliza o nome redis, que é resolvido pela rede do Compose.", "small")

    page()
    heading("7.2. Persistência depois da recriação")
    figure("02-depois.png", "Figura 2 - Nova consulta real após down e up. O valor armazenado continua disponível, embora os containers anteriores tenham sido removidos.")
    table(["Serviço", "ID antes (12 caracteres)", "ID depois (12 caracteres)"], [
        [service, result["containers_before"][service][:12], result["containers_after"][service][:12]]
        for service in ("api", "redis")
    ], [85, (width - 85) / 2, (width - 85) / 2])
    paragraph("Os IDs completos estão no arquivo resultado.json. A mudança de ambos os IDs, junto com a etapa que confirma a ausência dos containers entre down e up, demonstra uma recriação efetiva. O nome do volume antes e depois permanece:")
    code(result["volume"])
    paragraph("A captura sozinha não comprovaria persistência. A conclusão se apoia também na comparação programática dos IDs, na inspeção do volume e na igualdade do valor retornado após a nova inicialização. O log registra a presença dos arquivos em /data/appendonlydir.", "small")

    page()
    heading("8. Resultado dos testes")
    paragraph(f"Foram aprovadas {result['passed_checks']} verificações. A tabela transcreve os nomes e resultados do arquivo resultado.json da execução identificada na seção 6.")
    table(["Nº", "Verificação", "Resultado"], [
        [str(index), item["name"], "PASS" if item["passed"] else "FAIL"]
        for index, item in enumerate(result["checks"], 1)
    ], [30, width - 95, 65])
    paragraph("Os testes de largura usam viewport de 390 pixels. O PNG 03-mobile.png complementa as duas capturas inseridas no relatório e está disponível na pasta de evidências.", "small")

    page()
    heading("9. Dificuldades e soluções")
    heading("Ambiente local sem Docker e WSL", 2)
    paragraph("Na preparação dos arquivos, o computador Windows não possuía Docker instalado nem uma distribuição Linux via WSL. A execução foi transferida para um runner Ubuntu 24.04 do GitHub Actions. O relatório identifica esse ambiente, e o workflow preserva os comandos e artefatos da execução. Isso permitiu verificar os serviços reais e registrar a origem dos resultados.")
    heading("Reprodução a partir do ZIP", 2)
    paragraph("A revisão do script identificou que a coleta do SHA dependia de um clone Git. O código foi ajustado para aceitar também uma pasta extraída do ZIP: o SHA é usado quando disponível e a ausência de metadados Git não impede os testes. As evidências de entrega continuam vinculadas ao commit executado no GitHub Actions.")
    heading("Falha controlada de comunicação", 2)
    paragraph("O teste interrompeu o Redis de forma deliberada. /health e a consulta de valores retornaram 503; após a retomada, a API voltou a responder 200. Essa é uma condição induzida pelo teste, e não um incidente externo. Timeouts e tratamento de RedisError evitam que a falha seja apresentada como uma consulta bem-sucedida ou como uma chave inexistente.")
    heading("10. Conclusão e limites")
    paragraph("O ambiente atendeu ao objetivo do tema: uma API Python armazenou e recuperou valores em um Redis real. O Compose reuniu construção, rede, portas, configuração, disponibilidade inicial e persistência. As evidências mostram comunicação entre serviços e recuperação do valor após recriar os dois containers, com o mesmo volume nomeado.")
    paragraph("O foco é didático. A solução não oferece autenticação HTTP, TLS, alta disponibilidade ou backup. A API é publicada somente na interface local e o banco não publica porta, mas essas medidas não tornam o projeto pronto para produção. O teste de persistência envolve parada normal; não foi realizado teste de carga, corrupção de dados ou perda física do disco.")
    heading("11. Referências", 2)
    paragraph("Enunciado fornecido pelo professor Tiago Alves de Oliveira: Trabalho Prático - Fundamentos de Docker e Serviços com Docker Compose, CEFET-MG, Divinópolis, entrega em 02/12/2026. Documentações consultadas em 01/12/2026:", "small")
    for title, url in [
        ("Docker - Instalação do Engine no Ubuntu", "https://docs.docker.com/engine/install/ubuntu/"),
        ("Docker - Modelo de aplicação Compose", "https://docs.docker.com/compose/intro/compose-application-model/"),
        ("Docker - Ordem de inicialização e healthchecks", "https://docs.docker.com/compose/how-tos/startup-order/"),
        ("Docker - Volumes", "https://docs.docker.com/engine/storage/volumes/"),
        ("Redis - Cliente redis-py", "https://redis.io/docs/latest/develop/clients/redis-py/"),
        ("Redis - Persistência AOF", "https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/"),
        ("Flask - Execução com Gunicorn", "https://flask.palletsprojects.com/en/stable/deploying/gunicorn/"),
    ]:
        link(title, url)

    def decorate(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#cbdbe4"))
        canvas.line(44, 40, A4[0] - 44, 40)
        canvas.setFont("Vera", 7)
        canvas.setFillColor(GRAY)
        canvas.drawString(44, 27, "Programação em Linux | Redis + API Python")
        canvas.drawRightString(A4[0] - 44, 27, str(doc.page))
        if doc.page > 1:
            canvas.drawString(44, A4[1] - 29, "CEFET-MG | RELATÓRIO TÉCNICO")
        canvas.restoreState()

    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    doc = SimpleDocTemplate(str(docs / "relatorio.pdf"), pagesize=A4,
                            rightMargin=44, leftMargin=44, topMargin=50, bottomMargin=54,
                            title="Trabalho final - Redis + API Python", author=AUTHOR)
    doc.build(story, onFirstPage=decorate, onLaterPages=decorate)
    (docs / "relatorio.md").write_text("\n".join(markdown), encoding="utf-8")
    print("Gerados: docs/relatorio.pdf e docs/relatorio.md")


if __name__ == "__main__":
    main()
