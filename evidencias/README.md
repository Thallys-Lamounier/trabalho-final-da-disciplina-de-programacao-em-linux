# Evidências da validação em Linux

**Resultado:** 31/31 verificações aprovadas.  
**Ambiente:** GitHub Actions, Ubuntu 24.04, containers Linux.  
**Commit validado:** `631e0a5156c34c23a9eab83e4e2bdf128c0f14bf`.

[Execução completa no GitHub Actions](https://github.com/Thallys-Lamounier/trabalho-final-da-disciplina-de-programacao-em-linux/actions/runs/46661550562)

| Arquivo | Conteúdo |
| --- | --- |
| [resultado.json](validacao-2026-12-01/resultado.json) | Resultado de cada verificação, versões, IDs completos antes/depois, volume e origem da execução. |
| [execucao.log](validacao-2026-12-01/execucao.log) | Comandos e saídas reais de construção, HTTP, redis-cli, recriação e limpeza. |
| [01-antes.png](validacao-2026-12-01/01-antes.png) | Consulta real no navegador antes da recriação. |
| [02-depois.png](validacao-2026-12-01/02-depois.png) | Consulta real após a remoção e nova criação dos containers. |
| [03-mobile.png](validacao-2026-12-01/03-mobile.png) | Mesma aplicação em viewport de 390 pixels de largura. |

As capturas foram geradas por Chromium/Playwright conectado à API em execução
no runner Linux. Elas mostram a mesma chave e o mesmo valor antes/depois;
a comprovação da recriação também usa IDs diferentes de ambos os containers,
a preservação do volume e a igualdade do valor retornado. Esses dados estão
no JSON e no log, independentemente da aparência das imagens.

O artefato original `evidencias-linux` tem ID `15494753413` e digest SHA-256
`1c679d97c30ed5960287c9e48da285dd56468c447e06a267e6c30d53b967881a`.
Esse digest foi conferido antes da extração. Os arquivos estão preservados
no repositório e no ZIP para não depender da retenção do artefato no GitHub.

Para uma nova execução, use `python3 scripts/testar.py`. As evidências novas
ficam em `evidencias/ultima-execucao/`, que não substitui esta cópia histórica.
Para gerar também os PNGs, siga as instruções de Playwright no README e
acrescente `--capturas`.
