"""Cria um ZIP de entrega com lista explícita de arquivos permitidos."""

import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "entrega" / "trabalho-final-programacao-linux.zip"
ROOT_FILES = [
    "README.md", "Dockerfile", "docker-compose.yml", ".env.example",
    ".dockerignore", ".gitignore", ".gitattributes", "requirements.txt", "requirements-tools.txt", "evidencias/README.md",
]
DIRECTORIES = ["api", "scripts", "docs", "evidencias/validacao-2026-12-01", ".github", "relatorio-overleaf"]


def main():
    # ZIP independente, com main.tex na raiz para importação no Overleaf.
    DESTINATION.parent.mkdir(exist_ok=True)
    overleaf = ROOT / 'relatorio-overleaf'
    with zipfile.ZipFile(DESTINATION.parent / 'relatorio-overleaf.zip', 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(overleaf.rglob('*')):
            if path.is_file() and path.suffix not in ('.aux', '.log', '.out', '.toc', '.pdf'):
                archive.write(path, path.relative_to(overleaf).as_posix())
    files = [ROOT / name for name in ROOT_FILES]
    for directory in DIRECTORIES:
        files.extend(path for path in (ROOT / directory).rglob("*")
                     if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc")
    required = [ROOT / "docs/relatorio.pdf", ROOT / "evidencias/validacao-2026-12-01/resultado.json"]
    for path in files + required:
        if not path.is_file():
            raise SystemExit(f"Arquivo obrigatório ausente: {path.relative_to(ROOT)}")
    relative_files = sorted({path.relative_to(ROOT).as_posix(): path for path in files}.items())
    for relative, _ in relative_files:
        if any(part in (".git", ".venv", "node_modules") for part in Path(relative).parts):
            raise SystemExit("Diretório não permitido: " + relative)
        if Path(relative).name.startswith(".env") and Path(relative).name != ".env.example":
            raise SystemExit("Arquivo de configuração local não permitido: " + relative)
    manifest = "\n".join(hashlib.sha256(path.read_bytes()).hexdigest() + "  " + relative for relative, path in relative_files) + "\n"
    DESTINATION.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(DESTINATION, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for relative, path in relative_files:
            archive.write(path, "trabalho-final-programacao-linux/" + relative)
        archive.writestr("trabalho-final-programacao-linux/MANIFESTO-SHA256.txt", manifest)
    with zipfile.ZipFile(DESTINATION) as archive:
        invalid = archive.testzip()
        if invalid:
            raise SystemExit("Erro de integridade no ZIP: " + invalid)
    digest = hashlib.sha256(DESTINATION.read_bytes()).hexdigest()
    DESTINATION.with_suffix(".zip.sha256").write_text(digest + "  " + DESTINATION.name + "\n", encoding="ascii")
    print(f"ZIP validado: {DESTINATION.name} | {len(relative_files)} arquivos + manifesto | SHA256 {digest}")


if __name__ == "__main__":
    main()
