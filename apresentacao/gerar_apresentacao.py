"""
gerar_apresentacao.py: monta apresentacao/audio_lab_apresentacao.html (arquivo único, funciona offline)
a partir de apresentacao/fonte.html, embutindo figuras e áudios como data URI.

    python apresentacao/gerar_apresentacao.py      # precisa de Pillow e dos .wav (ver extrair_audios.py)

Marcadores na fonte: {{img:caminho.png}} e {{wav:caminho.wav}} (caminhos relativos à raiz do projeto).
Figuras grandes (> 400 KB) viram JPEG de até 1800 px de largura, para o arquivo final não ficar pesado.
Conferir: abrir o .html no navegador; setas mudam de slide, T inicia o cronômetro, N mostra as notas.
"""
import base64
import io
import re
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "apresentacao/fonte.html"
SAIDA = RAIZ / "apresentacao/audio_lab_apresentacao.html"


def data_uri(tipo, caminho):
    p = RAIZ / caminho
    if tipo == "wav":
        return "data:audio/wav;base64," + base64.b64encode(p.read_bytes()).decode()
    if p.stat().st_size <= 400_000:
        return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()
    im = Image.open(p).convert("RGB")
    if im.width > 1800:
        im = im.resize((1800, round(im.height * 1800 / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


html = re.sub(r"\{\{(img|wav):([^}]+)\}\}", lambda m: data_uri(m.group(1), m.group(2)), FONTE.read_text(encoding="utf-8"))
SAIDA.write_text(html, encoding="utf-8")
print(f"Gerado {SAIDA} ({SAIDA.stat().st_size / 1e6:.1f} MB)")
