"""
figuras_resultados.py: figuras do laps_test para o relatório e os slides (só lê CSVs; nada é recalculado no áudio).

    .venv/bin/python figuras_resultados.py

Entradas: docs/resultados/test_v2/{resumo_*.csv, qualidade_resumo.csv} e resultados_asr/test/*/falas_small.csv.
Saídas em docs/figuras/:
  qualidade_vs_wer.png  ΔSTOI (x) contra ΔWER (y), cada ponto = técnica × condição; a mensagem central
  sdi_babble0.png       decomposição do erro (substituições, remoções, inserções) com babble a 0 dB
  por_fala.png          fala a fala: quantas melhoraram, empataram ou pioraram com a mistura e com a U-Net
Conferir: os valores impressos batem com os CSVs (ex.: babble 0 dB, U-Net D = 18,1).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parent
RES, ASR, OUT = RAIZ / "docs/resultados/test_v2", RAIZ / "resultados_asr/test", RAIZ / "docs/figuras"
OUT.mkdir(parents=True, exist_ok=True)
TXT, TXT2, GRADE = "#191919", "#666666", "#e6e6e6"
COR = {"mistura@0.5": "#257de0", "unet": "#f47230", "pm_seletivo": "#00b894", "wiener+pm_sel": "#6a4ce2",
       "nenhum": "#8a8985"}
ROT = {"nenhum": "Sem filtro", "pm_seletivo": "PM seletivo", "wiener+pm_sel": "Wiener + PM sel.",
       "unet": "U-Net", "mistura@0.5": "Mistura 0,5"}
plt.rcParams.update({"font.size": 11, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
                     "ytick.color": TXT2, "axes.spines.top": False, "axes.spines.right": False})


def virgula(x, nd=1):
    return f"{x:.{nd}f}".replace(".", ",")


# 1. Qualidade do sinal × erro de transcrição -----------------------------------------------------------
q = pd.read_csv(RES / "qualidade_resumo.csv")
pontos = []
for ruido in ["branco", "babble"]:
    r = pd.read_csv(RES / f"resumo_{ruido}.csv")
    for snr in [0, 5, 10]:
        qq = q[(q.ruido == ruido) & (q.snr_entrada == snr)].set_index("metodo").STOI
        rr = r[r.condicao == f"snr{snr}"].set_index("frente")
        for fr in ["pm_seletivo", "wiener+pm_sel", "unet", "mistura@0.5"]:
            pontos.append(dict(ruido=ruido, snr=snr, frente=fr, dstoi=qq[fr] - qq["ruidoso"],
                               dwer=rr.loc[fr, "delta_vs_nenhum"], lo=rr.loc[fr, "delta_lo"], hi=rr.loc[fr, "delta_hi"]))
p = pd.DataFrame(pontos)
fig, ax = plt.subplots(figsize=(8.4, 5.6))
ax.axhline(0, color=TXT2, lw=1)
ax.axvline(0, color=GRADE, lw=1)
for fr, g in p.groupby("frente", sort=False):
    for ruido, mk in [("branco", "o"), ("babble", "^")]:
        h = g[g.ruido == ruido]
        ax.errorbar(h.dstoi, h.dwer, yerr=[h.dwer - h.lo, h.hi - h.dwer], fmt=mk, ms=8, color=COR[fr],
                    mec="white", mew=1.5, elinewidth=1, capsize=0, zorder=3)
for fr, (dx, dy) in {"unet": (0.004, 1.2), "mistura@0.5": (0.004, -1.6), "pm_seletivo": (-0.003, 1.6),
                     "wiener+pm_sel": (0.004, 1.4)}.items():
    g = p[p.frente == fr].sort_values("dwer").iloc[-1 if fr != "mistura@0.5" else 0]
    ax.annotate(ROT[fr], (g.dstoi, g.dwer), (g.dstoi + dx, g.dwer + dy), color=TXT, fontsize=10.5,
                fontweight="bold", arrowprops=dict(arrowstyle="-", color=COR[fr], lw=1))
ax.text(0.995, 0.02, "abaixo de 0: transcreve melhor que sem filtro", transform=ax.transAxes, ha="right",
        color=TXT2, fontsize=9.5)
ax.text(0.995, 0.97, "acima de 0: transcreve pior", transform=ax.transAxes, ha="right", va="top", color=TXT2,
        fontsize=9.5)
leg = [plt.Line2D([], [], marker=m, ls="", color=TXT2, ms=8, label=l) for m, l in [("o", "ruído branco"), ("^", "babble")]]
leg += [plt.Line2D([], [], marker="s", ls="", color=COR[f], ms=9, label=ROT[f]) for f in COR if f != "nenhum"]
ax.legend(handles=leg, loc="upper left", frameon=False, fontsize=9.5)
ax.set_xlabel("Ganho de inteligibilidade do sinal (ΔSTOI contra sem filtro)  →  sinal melhor")
ax.set_ylabel("Δ WER contra sem filtro (pontos, IC 95%)")
ax.set_title("Melhorar o sinal não é reconhecer melhor (laps_test, 500 falas, SNR 0, 5 e 10 dB)",
             loc="left", fontsize=12, color=TXT)
fig.tight_layout()
fig.savefig(OUT / "qualidade_vs_wer.png", dpi=160)
plt.close(fig)
print(p.round(3).to_string(index=False))

# 2. Decomposição do erro, babble a 0 dB ------------------------------------------------------------------
r = pd.read_csv(RES / "resumo_babble.csv")
r = r[r.condicao == "snr0"].set_index("frente").loc[list(ROT)]
partes = [("S", "Substituições", "#5c5b57"), ("D", "Remoções (palavras perdidas)", "#f47230"),
          ("I", "Inserções", "#b9b8b3")]
fig, ax = plt.subplots(figsize=(8.4, 4.2))
y = range(len(r))[::-1]
esq = [0.0] * len(r)
for col, nome, cor in partes:
    ax.barh(list(y), r[col], left=esq, color=cor, height=0.62, edgecolor="white", linewidth=2, label=nome)
    for yi, x0, v in zip(y, esq, r[col]):
        if v >= 6:
            ax.text(x0 + v / 2, yi, virgula(v), ha="center", va="center", fontsize=9.5,
                    color="white" if cor != "#b9b8b3" else TXT)
    esq = [a + b for a, b in zip(esq, r[col])]
for yi, tot in zip(y, r.WER):
    ax.text(tot + 0.8, yi, f"WER {virgula(tot)}%", va="center", fontsize=10, color=TXT)
ax.set_yticks(list(y), [ROT[f] for f in r.index])
ax.set_xlim(0, 82)
ax.set_xlabel("% das palavras de referência")
ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=3, frameon=False, fontsize=9.5)
ax.set_title("Babble a 0 dB: a U-Net apaga palavras; a mistura as devolve", loc="left", fontsize=12,
             color=TXT, pad=28)
fig.tight_layout()
fig.savefig(OUT / "sdi_babble0.png", dpi=160)
plt.close(fig)
print(r[["WER", "S", "D", "I"]].round(1).to_string())

# 3. Fala a fala ------------------------------------------------------------------------------------------
conds = [("branco", 5), ("branco", 0), ("babble", 5), ("babble", 0)]
linhas = []
for ruido, snr in conds:
    d = pd.read_csv(ASR / f"{ruido}_{snr}/falas_small.csv").pivot(index="id", columns="frente", values="erros")
    for fr in ["unet", "mistura@0.5"]:
        dif = d[fr] - d["nenhum"]
        linhas.append(dict(cond=f"{ruido} {snr} dB", frente=fr, melhor=(dif < 0).sum(), igual=(dif == 0).sum(),
                           pior=(dif > 0).sum()))
f = pd.DataFrame(linhas)
fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
cores = [("melhor", "menos erros", "#257de0"), ("igual", "mesmo nº de erros", "#d4d3ce"),
         ("pior", "mais erros", "#f47230")]
for ax, fr in zip(axs, ["mistura@0.5", "unet"]):
    g = f[f.frente == fr].iloc[::-1]
    esq = [0] * len(g)
    for col, nome, cor in cores:
        ax.barh(g.cond, g[col], left=esq, color=cor, height=0.62, edgecolor="white", linewidth=2, label=nome)
        for yi, x0, v in zip(range(len(g)), esq, g[col]):
            if v >= 40:
                ax.text(x0 + v / 2, yi, str(v), ha="center", va="center", fontsize=9.5,
                        color=TXT if cor == "#d4d3ce" else "white")
        esq = [a + b for a, b in zip(esq, g[col])]
    ax.set_title(f"{ROT[fr]} contra sem filtro", loc="left", fontsize=11.5, color=TXT)
    ax.set_xlim(0, 500)
    ax.set_xlabel("número de falas (de 500)")
axs[0].legend(loc="lower left", bbox_to_anchor=(0, 1.08), ncol=3, frameon=False, fontsize=9.5)
fig.suptitle("Fala a fala, o efeito varia: o ganho médio vem de mais falas melhorando do que piorando",
             x=0.01, ha="left", fontsize=12, color=TXT)
fig.tight_layout()
fig.savefig(OUT / "por_fala.png", dpi=160)
plt.close(fig)
print(f.to_string(index=False))
