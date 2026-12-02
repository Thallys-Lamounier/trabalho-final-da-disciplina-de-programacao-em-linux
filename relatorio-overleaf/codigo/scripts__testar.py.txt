"""Teste real com Docker Compose; cria e remove somente um projeto temporário."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import shutil
import socket
import subprocess
import sys
import traceback
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capturas", action="store_true", help="Usar Playwright para capturas reais.")
    parser.add_argument("--saida", type=Path, default=ROOT / "evidencias" / "ultima-execucao")
    args = parser.parse_args()
    output = args.saida.resolve()
    output.mkdir(parents=True, exist_ok=True)
    project = "pl-teste-" + uuid4().hex[:12]
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    env = {**os.environ, "API_PORT": str(port)}
    compose = ["docker", "compose", "-p", project, "-f", str(ROOT / "docker-compose.yml")]
    base_url = f"http://127.0.0.1:{port}"
    report = {
        "status": "running", "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(), "project": project, "port": port,
        "run_url": (f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/"
                    f"{os.environ['GITHUB_RUN_ID']}") if os.getenv("GITHUB_RUN_ID") else None,
        "checks": [], "screenshots": [],
    }
    log_file = (output / "execucao.log").open("w", encoding="utf-8")

    def log(message):
        print(message, flush=True)
        log_file.write(message + "\n")
        log_file.flush()

    def run(command, *, allow_failure=False, timeout=600):
        log("$ " + " ".join(command))
        result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True,
                                text=True, encoding="utf-8", errors="replace", timeout=timeout)
        log(result.stdout.rstrip())
        if result.stderr:
            log(result.stderr.rstrip())
        if result.returncode and not allow_failure:
            raise RuntimeError(f"Comando falhou (código {result.returncode}): {command}")
        return result.stdout.strip()

    def check(name, actual, expected):
        passed = actual == expected
        report["checks"].append({"name": name, "passed": passed, "actual": actual, "expected": expected})
        log(f"{'PASS' if passed else 'FAIL'} | {name} | {actual!r}")
        if not passed:
            raise AssertionError(f"{name}: esperado {expected!r}; recebido {actual!r}")

    def request(method, path, data=None, raw=None):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8") if data is not None else raw
        headers = {"Content-Type": "application/json"} if payload is not None else {}
        req = Request(base_url + path, data=payload, headers=headers, method=method)
        try:
            response = urlopen(req, timeout=10)
        except HTTPError as error:
            response = error
        with response:
            body = response.read().decode("utf-8")
            status = response.status
        parsed = json.loads(body) if body else None
        log(f"HTTP {method} {path} -> {status} {body[:600].strip()}")
        return status, parsed

    def screenshot(filename):
        if not args.capturas:
            return
        from playwright.sync_api import expect, sync_playwright
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 1000}, locale="pt-BR")
            page.goto(base_url, wait_until="networkidle")
            expect(page.locator("#health")).to_have_text("Redis conectado · PONG")
            page.get_by_label("Chave", exact=True).fill("disciplina")
            page.get_by_label("Valor", exact=True).fill("Docker Compose com Redis: dado persistente")
            page.get_by_role("button", name="Consultar", exact=True).click()
            expect(page.locator("#request-line")).to_contain_text("HTTP 200")
            expect(page.locator("#response")).to_contain_text("Docker Compose com Redis: dado persistente")
            page.screenshot(path=str(output / filename), full_page=True)
            # Verifica também a usabilidade em uma largura de celular.
            page.set_viewport_size({"width": 390, "height": 844})
            check("Interface sem rolagem horizontal: " + filename,
                  page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), True)
            if filename == "01-antes.png":
                page.screenshot(path=str(output / "03-mobile.png"), full_page=True)
                report["screenshots"].append("03-mobile.png")
            browser.close()
        report["screenshots"].append(filename)

    owns_project = False
    try:
        report["commit"] = os.getenv("GITHUB_SHA") or (
            run(["git", "rev-parse", "HEAD"], allow_failure=True) if shutil.which("git") else ""
        ) or "copia-sem-git"
        report["docker_version"] = run(["docker", "--version"])
        report["compose_version"] = run(["docker", "compose", "version"])
        report["docker_server"] = run(["docker", "info", "--format", "{{.ServerVersion}} / {{.OperatingSystem}} / {{.Architecture}}"])
        run(["docker", "run", "--rm", "hello-world"])
        run(compose + ["config", "--quiet"])
        check("Projeto de teste começa sem containers", run(compose + ["ps", "-a", "-q"]), "")
        owns_project = True
        run(compose + ["up", "-d", "--build", "--wait", "--wait-timeout", "120"])
        report["containers_before"] = {service: run(compose + ["ps", "-q", service]) for service in ("api", "redis")}
        run(compose + ["ps"])
        report["python_version"] = run(compose + ["exec", "-T", "api", "python", "--version"])
        report["redis_version"] = run(compose + ["exec", "-T", "redis", "redis-server", "--version"])
        report["python_packages"] = run(compose + ["exec", "-T", "api", "pip", "freeze"])
        check("Healthcheck HTTP confirma PONG", request("GET", "/health"), (200, {"status": "ok", "redis": "PONG"}))
        check("Inserção de valor Unicode", request("PUT", "/api/valores/disciplina", {"valor": "Programação em Linux"}),
              (200, {"chave": "disciplina", "valor": "Programação em Linux"}))
        check("Consulta recupera valor gravado", request("GET", "/api/valores/disciplina"),
              (200, {"chave": "disciplina", "valor": "Programação em Linux"}))
        final_value = "Docker Compose com Redis: dado persistente"
        check("Atualização de chave existente", request("PUT", "/api/valores/disciplina", {"valor": final_value}),
              (200, {"chave": "disciplina", "valor": final_value}))
        check("Redis CLI confirma o dado da API", run(compose + ["exec", "-T", "redis", "redis-cli", "--raw", "GET", "pl:disciplina"]), final_value)
        report["communication"] = json.loads(run(compose + ["exec", "-T", "api", "python", "-c",
            "import json,socket; from app import db; print(json.dumps({'dns_redis':socket.gethostbyname('redis'),'ping':db.ping(),'value':db.get('pl:disciplina')}))"]))
        check("API se comunica com Redis pelo DNS interno", report["communication"]["ping"], True)
        mounts = json.loads(run(["docker", "inspect", "--format", "{{json .Mounts}}", report["containers_before"]["redis"]]))
        report["volume"] = next(item["Name"] for item in mounts if item["Destination"] == "/data" and item["Type"] == "volume")
        check("AOF está habilitado", run(compose + ["exec", "-T", "redis", "redis-cli", "--raw", "CONFIG", "GET", "appendonly"]).splitlines()[-1], "yes")
        screenshot("01-antes.png")

        check("Chave ausente retorna 404", request("GET", "/api/valores/nao_existe")[0], 404)
        check("Chave inválida retorna 400", request("PUT", "/api/valores/invalida%20chave", {"valor": "x"})[0], 400)
        check("JSON malformado retorna 400", request("PUT", "/api/valores/erro", raw=b"{")[0], 400)
        check("Objeto sem valor retorna 400", request("PUT", "/api/valores/erro", {})[0], 400)
        check("Valor numérico retorna 400", request("PUT", "/api/valores/erro", {"valor": 123})[0], 400)
        check("Valor acima de 4096 caracteres retorna 400", request("PUT", "/api/valores/erro", {"valor": "a" * 4097})[0], 400)
        check("Corpo acima de 32 KiB retorna 413", request("PUT", "/api/valores/erro", {"valor": "a" * 40000})[0], 413)
        check("Método não permitido retorna 405", request("POST", "/api/valores/erro", {"valor": "x"})[0], 405)
        check("String vazia pode ser armazenada", request("PUT", "/api/valores/vazio", {"valor": ""})[0], 200)
        check("String vazia não é confundida com ausência", request("GET", "/api/valores/vazio"), (200, {"chave": "vazio", "valor": ""}))
        check("Exclusão retorna 204", request("DELETE", "/api/valores/vazio")[0], 204)
        check("Chave excluída retorna 404", request("GET", "/api/valores/vazio")[0], 404)
        check("Excluir chave ausente retorna 404", request("DELETE", "/api/valores/vazio")[0], 404)

        run(compose + ["stop", "redis"])
        check("Health retorna 503 com Redis parado", request("GET", "/health")[0], 503)
        check("Consulta retorna 503 com Redis parado", request("GET", "/api/valores/disciplina")[0], 503)
        run(compose + ["up", "-d", "--wait", "--wait-timeout", "120"])
        check("API recupera conexão após retorno do Redis", request("GET", "/health")[0], 200)

        # Não usar --volumes aqui: o teste verifica a sobrevivência do volume.
        run(compose + ["down"])
        check("Containers foram removidos", run(compose + ["ps", "-a", "-q"]), "")
        run(["docker", "volume", "inspect", report["volume"]])
        run(compose + ["up", "-d", "--wait", "--wait-timeout", "120"])
        report["containers_after"] = {service: run(compose + ["ps", "-q", service]) for service in ("api", "redis")}
        for service in ("api", "redis"):
            check(f"Container {service} foi efetivamente recriado", bool(report["containers_after"][service]) and report["containers_before"][service] != report["containers_after"][service], True)
        check("Valor persiste após recriação completa", request("GET", "/api/valores/disciplina"),
              (200, {"chave": "disciplina", "valor": final_value}))
        mounts_after = json.loads(run(["docker", "inspect", "--format", "{{json .Mounts}}", report["containers_after"]["redis"]]))
        check("Mesmo volume reutilizado", next(item["Name"] for item in mounts_after if item["Destination"] == "/data"), report["volume"])
        run(compose + ["exec", "-T", "redis", "sh", "-c", "ls -l /data/appendonlydir"])
        screenshot("02-depois.png")
        report["status"] = "passed"
    except Exception as error:
        report["status"] = "failed"
        report["error"] = str(error)
        log(traceback.format_exc())
    finally:
        if owns_project:
            try:
                run(compose + ["logs", "--no-color", "--tail", "150"], allow_failure=True)
                # Só descarta o projeto temporário criado por esta execução.
                run(compose + ["down", "--volumes", "--remove-orphans"])
                report["cleanup"] = "completed"
            except Exception as error:
                report["cleanup"] = str(error)
                report["status"] = "failed"
        report["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        report["passed_checks"] = sum(item["passed"] for item in report["checks"])
        (output / "resultado.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        log(f"RESULTADO: {report['status']} | {report['passed_checks']}/{len(report['checks'])} verificações")
        log_file.close()
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
