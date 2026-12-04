"""
dados_unet_explicada.py: embute em apresentacao/unet_explicada_v2.html o exemplo com voz real
(espectrogramas, máscara da U-Net, mapas internos de cada bloco, forma de onda e os 4 áudios), entre os marcadores
<!--DADOS_REAIS_INICIO--> e <!--DADOS_REAIS_FIM-->. Pode ser rodado de novo sem duplicar nada.

    ~/.venvs/audio_lab/bin/python apresentacao/dados_unet_explicada.py

Entrada: apresentacao/audios/voz/*.wav (saídas do demo.py; recuperáveis com extrair_audios.py)
         e modelos/unet_v1/best.pt.
Espectrogramas: mesma STFT do projeto (512/128, Hann), em dB, 0 dB = máximo do "sem filtro"
(o "sem ruído" usa o próprio máximo, como em figura_demo_voz.py). Guardados como uint8
(0 = −80 dB, 255 = 0 dB), com as frequências reduzidas de 257 para 128 (máximo de cada par).
"""
import base64
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "treino"))
import edp_lab as L  # noqa: E402
import modelo as M  # noqa: E402

HTML = RAIZ / "apresentacao/unet_explicada_v2.html"
VOZ = RAIZ / "apresentacao/audios/voz"
NOMES = ["0_silencio", "1_nenhum", "2_unet", "3_mistura_0.5"]
INI, FIM = "<!--DADOS_REAIS_INICIO-->", "<!--DADOS_REAIS_FIM-->"


def b64(a):
    return base64.b64encode(np.ascontiguousarray(a, dtype=np.uint8).tobytes()).decode()


def reduz_freq(S):
    """257 linhas -> 128 (máximo de cada par; a linha de 8 kHz é descartada)."""
    return np.maximum(S[0:256:2], S[1:256:2])


def espec_u8(y, ref):
    S = L.espec_db_de_sinal(y, ref)
    S = reduz_freq(np.clip(S, -80, 0))
    return np.round((S + 80) / 80 * 255)


def mascara_unet(y, mapas=None):
    """Repete treino/modelo.py:realcar, mas devolve a máscara (0..1) em vez do áudio.
    Se `mapas` for um dict, guarda nele a saída de cada bloco (enc1..enc4, fundo, dec4..dec1)."""
    modelo, _ = M.carregar(RAIZ / "modelos/unet_v1/best.pt")
    if mapas is not None:
        def gancho(nome):
            return lambda mod, ent, sai: mapas.__setitem__(nome, sai[0].numpy())
        for i, e in enumerate(modelo.enc):
            e.register_forward_hook(gancho(f"enc{i + 1}"))
        modelo.fundo.register_forward_hook(gancho("fundo"))
        for j, d in enumerate(modelo.dec):
            d.register_forward_hook(gancho(f"dec{len(modelo.dec) - j}"))
    janela = torch.hann_window(M.N_FFT)
    y = y - y.mean()
    yt = torch.from_numpy((y * 0.9 / (np.max(np.abs(y)) + 1e-9)).astype(np.float32))[None]
    X = M.stft(yt, janela)
    with torch.no_grad():
        m = modelo(M.feature(X.abs())[:, None])[0, 0].numpy()
    return m


def etapas_unet(mapas, nf, nt):
    """Um canal por bloco (o de maior desvio-padrão = mais contraste), cortado à região sem
    preenchimento, reduzido a no máximo 128 × 404 (média 2×2) e levado a 0..255 (percentis 1 e 99)."""
    ordem = ["enc1", "enc2", "enc3", "enc4", "fundo", "dec4", "dec3", "dec2", "dec1"]
    nivel = {"enc1": 0, "enc2": 1, "enc3": 2, "enc4": 3, "fundo": 4, "dec4": 3, "dec3": 2, "dec2": 1, "dec1": 0}
    saida = []
    for nome in ordem:
        a = mapas[nome]
        c, l = a.shape[0], nivel[nome]
        h, w = -(-nf // 2 ** l), -(-nt // 2 ** l)
        a = a[:, :h, :w]
        k = int(a.reshape(c, -1).std(1).argmax())
        x = a[k]
        if x.shape[0] > 128:
            x = x[: x.shape[0] // 2 * 2, : x.shape[1] // 2 * 2]
            x = x.reshape(x.shape[0] // 2, 2, x.shape[1] // 2, 2).mean((1, 3))
        lo, hi = np.percentile(x, [1, 99])
        x = np.round(np.clip((x - lo) / (hi - lo + 1e-9), 0, 1) * 255)
        saida.append({"nome": nome, "canais": c, "canal": k, "h": h, "w": w,
                      "nf": int(x.shape[0]), "nt": int(x.shape[1]), "d": b64(x)})
    return saida


def main():
    sinais = {k: sf.read(VOZ / f"{k}.wav", dtype="float32")[0] for k in NOMES}
    sr = sf.info(VOZ / "1_nenhum.wav").samplerate
    assert sr == L.SR, sr
    ref_ruid = L.stft(sinais["1_nenhum"]).ref
    esp = {k: espec_u8(sinais[k], L.stft(sinais[k]).ref if k == "0_silencio" else ref_ruid) for k in NOMES}

    mapas = {}
    m = mascara_unet(sinais["1_nenhum"], mapas)
    etapas = etapas_unet(mapas, *m.shape)
    m128 = np.minimum(m[0:256:2], m[1:256:2])          # mínimo do par: não esconde buracos
    n_quadros = m.shape[1]
    # "pontos fortes": acima de −30 dB no sem filtro (0 dB = máximo), os mais prováveis de ser fala
    forte = L.espec_db_de_sinal(sinais["1_nenhum"], ref_ruid) > -30
    stats = {
        "media": float(np.mean(m)),
        "abaixo_0_5": float(np.mean(m < 0.5)),
        "fortes": float(np.mean(forte)),
        "fortes_abaixo_0_1": float(np.mean(m[forte] < 0.1)),
    }
    # máscara média abaixo de 4 kHz nos trechos em que a U-Net apagou fala e no resto da fala
    t = np.arange(m.shape[1]) * L.HOP / L.SR
    grave = np.arange(m.shape[0]) * L.SR / L.N_FFT < 4000
    def media_em(*faixas):
        s = np.zeros_like(t, dtype=bool)
        for a, b in faixas:
            s |= (t >= a) & (t < b)
        return float(m[np.ix_(grave, s)].mean())
    stats["buracos"] = media_em((1.0, 1.5), (4.5, 6.0))
    stats["resto_fala"] = media_em((0.0, 1.0), (1.5, 4.5))

    # forma de onda da fala limpa: mínimo e máximo por coluna (600 colunas)
    y0 = sinais["0_silencio"]
    cols = 600
    blocos = np.array_split(y0 / (np.max(np.abs(y0)) + 1e-9), cols)
    onda = np.array([[b.min(), b.max()] for b in blocos])
    onda_u8 = np.round((onda + 1) / 2 * 255)

    dados = {
        "sr": L.SR, "hop": L.HOP, "nfft": L.N_FFT, "nf": 128,
        "dur": {k: len(sinais[k]) / L.SR for k in NOMES},
        "esp": {k: {"nt": int(esp[k].shape[1]), "d": b64(esp[k])} for k in NOMES},
        "masc": {"nt": int(n_quadros), "d": b64(np.round(m128 * 255))},
        "stats": stats,
        "etapas": etapas,
        "onda": b64(onda_u8.reshape(-1)),
        "wav": {k: "data:audio/wav;base64," + base64.b64encode((VOZ / f"{k}.wav").read_bytes()).decode() for k in NOMES},
    }
    bloco = f"{INI}\n<script>window.DADOS_REAIS={json.dumps(dados, separators=(',', ':'))};</script>\n{FIM}"

    html = HTML.read_text(encoding="utf-8")
    if INI in html:
        html = re.sub(re.escape(INI) + r".*?" + re.escape(FIM), lambda _: bloco, html, flags=re.S)
    else:
        html = html.replace("<script>\n(function(){", bloco + "\n<script>\n(function(){", 1)
    HTML.write_text(html, encoding="utf-8")
    print(f"Embutido em {HTML.name}: {len(bloco) / 1e6:.2f} MB de dados; máscara: {stats}")
    print("quadros:", {k: esp[k].shape[1] for k in NOMES}, "máscara:", n_quadros)


if __name__ == "__main__":
    main()
