"""
gerar_docx.py: converte docs/RELATORIO_FINAL.md em docs/RELATORIO_FINAL.docx (Word) com o pandoc.

    .venv/bin/python gerar_docx.py            # recusa sobrescrever um .docx existente
    .venv/bin/python gerar_docx.py --forcar   # sobrescreve (perde edições feitas direto no .docx)

Requer: uv pip install pypandoc_binary  (pandoc embutido, sem instalar no sistema).
Imagens referenciadas no .md são buscadas a partir de docs/. Conferir: abrir o .docx no Word/LibreOffice.
"""
import sys
from pathlib import Path

import pypandoc

RAIZ = Path(__file__).resolve().parent
ENTRADA = RAIZ / "docs/RELATORIO_FINAL.md"
SAIDA = RAIZ / "docs/RELATORIO_FINAL.docx"

if SAIDA.exists() and "--forcar" not in sys.argv:
    sys.exit(f"{SAIDA.name} já existe e pode ter edições feitas no Word. Para sobrescrever: --forcar")
pypandoc.convert_file(str(ENTRADA), "docx", outputfile=str(SAIDA),
                      extra_args=[f"--resource-path={RAIZ / 'docs'}", "--toc", "--toc-depth=2",
                                  "-M", "toc-title=Sumário", "-M", "lang=pt-BR"])
print(f"Gerado {SAIDA} ({SAIDA.stat().st_size / 1024:.0f} KB)")
