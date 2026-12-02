"""Compila o relatório LaTeX canônico e atualiza docs/relatorio.pdf."""
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'relatorio-overleaf'

def main():
    with tempfile.TemporaryDirectory(prefix='relatorio-pl-') as directory:
        build = Path(directory)
        if shutil.which('tectonic'):
            command = ['tectonic', '--outdir', str(build), str(SOURCE / 'main.tex')]
        elif shutil.which('latexmk'):
            command = ['latexmk', '-xelatex', '-interaction=nonstopmode', '-halt-on-error', '-outdir=' + str(build), 'main.tex']
        else:
            raise SystemExit('Instale Tectonic ou latexmk/XeLaTeX, ou importe entrega/relatorio-overleaf.zip no Overleaf e selecione XeLaTeX.')
        subprocess.run(command, cwd=SOURCE, check=True)
        shutil.copy2(build / 'main.pdf', ROOT / 'docs' / 'relatorio.pdf')
    print('PDF compilado do LaTeX: docs/relatorio.pdf')

if __name__ == '__main__':
    main()
