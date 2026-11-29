"""
figura_fluxo.py: diagrama das rotas comparadas (seção 4.1 do relatório). Não lê dados; só desenha.

    .venv/bin/python figura_fluxo.py

Saída: docs/figuras/fluxo_rotas.png (300 dpi).
Mensagem: cada fala ruidosa segue UMA rota por vez até o Whisper; as rotas são comparadas, não encadeadas.
Cores iguais às de figuras_resultados.py.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

RAIZ = Path(__file__).resolve().parent
OUT = RAIZ / "docs/figuras"
OUT.mkdir(parents=True, exist_ok=True)
TXT, TXT2, BORDA = "#191919", "#555555", "#bdbdbd"

ROTAS = [  # (título, detalhe, cor) — cores de figuras_resultados.py
    ("Sem filtro (controle)", "nenhum processamento", "#8a8985"),
    ("PM seletivo", "STFT → EDP na magnitude em dB → ISTFT", "#00b894"),
    ("Wiener + PM seletivo", "STFT → ganho de Wiener → PM sel. → ISTFT", "#6a4ce2"),
    ("U-Net", "STFT → máscara aprendida (0 a 1) → ISTFT", "#f47230"),
    ("Mistura 0,5", "0,5 · saída da U-Net + 0,5 · y  (forma de onda)", "#257de0"),
]


def caixa(ax, x, y, w, h, cor_borda=BORDA, fundo="white", lw=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                fc=fundo, ec=cor_borda, lw=lw))


def seta(ax, a, b, cor=TXT2, estilo="-|>", ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=estilo, mutation_scale=12, color=cor, lw=1.2,
                                 linestyle=ls, connectionstyle=f"arc3,rad={rad}"))


fig, ax = plt.subplots(figsize=(10, 4.9))
ax.set_xlim(0, 10)
ax.set_ylim(-0.3, 4.6)
ax.axis("off")

# entrada
caixa(ax, 0.1, 1.65, 1.9, 1.3)
ax.text(1.05, 2.55, "Fala com ruído  y", ha="center", va="center", fontsize=11, weight="bold", color=TXT)
ax.text(1.05, 2.1, "LapsBM + branco,\nbabble ou marrom\n(SNR exato)", ha="center", va="center",
        fontsize=8.5, color=TXT2, linespacing=1.3)

# rotas
xr, wr, hr, gap = 2.75, 4.35, 0.62, 0.2
ys = [3.75 - i * (hr + gap) for i in range(len(ROTAS))]
for (tit, det, cor), y in zip(ROTAS, ys):
    caixa(ax, xr, y, wr, hr)
    ax.add_patch(FancyBboxPatch((xr, y), 0.12, hr, boxstyle="square,pad=0", fc=cor, ec=cor))
    ax.text(xr + 0.28, y + hr * 0.66, tit, va="center", fontsize=10.5, weight="bold", color=TXT)
    ax.text(xr + 0.28, y + hr * 0.28, det, va="center", fontsize=8.5, color=TXT2)
    seta(ax, (2.0, 2.3), (xr - 0.02, y + hr / 2))
    seta(ax, (xr + wr + 0.02, y + hr / 2), (7.85, 2.3))

# a mistura reaproveita a saída da U-Net
yu, ym = ys[3], ys[4]
seta(ax, (xr + wr - 0.35, yu + 0.02), (xr + wr - 0.35, ym + hr - 0.02), cor="#257de0", ls="--")

# saída
caixa(ax, 7.85, 1.65, 2.05, 1.3)
ax.text(8.875, 2.55, "Whisper small", ha="center", va="center", fontsize=11, weight="bold", color=TXT)
ax.text(8.875, 2.1, "texto → WER e CER\nde cada rota,\ncomparados (IC 95%)", ha="center", va="center",
        fontsize=8.5, color=TXT2, linespacing=1.3)

ax.text(5.0, -0.25, "Uma rota por vez, mesma fala e mesmo ruído em todas. Nas rotas com STFT, só a magnitude é "
        "processada e a fase original é mantida;\nantes do Whisper, o áudio processado é igualado em energia "
        "(RMS) ao de entrada.", ha="center", va="bottom", fontsize=8.3, color=TXT2, linespacing=1.35)

fig.tight_layout(pad=0.3)
saida = OUT / "fluxo_rotas.png"
fig.savefig(saida, dpi=300, facecolor="white")
print(f"Gerado {saida}")
