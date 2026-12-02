"""
extrair_audios.py: recupera os .wav da apresentação a partir do HTML final (que está no Git).

    python apresentacao/extrair_audios.py

Os .wav não vão para o Git (*.wav no .gitignore), mas ficam embutidos como data URI em
apresentacao/audio_lab_apresentacao.html, na mesma ordem dos marcadores {{wav:...}} de fonte.html.
Não sobrescreve arquivos existentes que tenham conteúdo diferente; avisa e pula.
"""
import base64
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
fonte = (RAIZ / "apresentacao/fonte.html").read_text(encoding="utf-8")
html = (RAIZ / "apresentacao/audio_lab_apresentacao.html").read_text(encoding="utf-8")

caminhos = re.findall(r"\{\{wav:([^}]+)\}\}", fonte)
dados = re.findall(r"data:audio/wav;base64,([A-Za-z0-9+/=]+)", html)
if len(caminhos) != len(dados):
    raise SystemExit(f"fonte tem {len(caminhos)} áudios e o HTML {len(dados)}: remonte ou confira a fonte")

for caminho, b64 in zip(caminhos, dados):
    p = RAIZ / caminho
    conteudo = base64.b64decode(b64)
    if p.exists():
        print(("igual   " if p.read_bytes() == conteudo else "DIFERENTE, pulado ") + caminho)
        continue
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(conteudo)
    print("criado  " + caminho)
