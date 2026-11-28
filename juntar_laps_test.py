"""juntar_laps_test.py: junta as condições do laps_test (resultados_asr/test/<ruido>_<cond>/) por tipo de ruído,
recalcula o resumo (WER/CER/S/D/I, IC95% bootstrap pareado) e copia a qualidade do sinal para docs/resultados/test_v2/.
    .venv/bin/python juntar_laps_test.py
"""
import shutil
from pathlib import Path
import pandas as pd
import benchmark_asr as B

RAIZ = Path(__file__).resolve().parent
ENT, SAI = RAIZ / "resultados_asr/test", RAIZ / "docs/resultados/test_v2"
SAI.mkdir(parents=True, exist_ok=True)
FRENTES = ["nenhum", "pm_seletivo", "wiener+pm_sel", "unet", "mistura@0.5"]
limpo = pd.read_csv(ENT / "branco_limpo/falas_small.csv")
limpo = limpo[limpo.condicao == "limpo"]
tabela = []
for ruido in ["branco", "babble", "marrom"]:
    partes = [limpo] + [pd.read_csv(d / "falas_small.csv") for d in sorted(ENT.glob(f"{ruido}_*"))
                        if d.name != "branco_limpo"]
    df = pd.concat(partes)
    df = df[~((df.condicao == "limpo") & df.duplicated(["id", "condicao", "frente"]))]
    ordem = ["limpo"] + sorted({c for c in df.condicao if c != "limpo"}, key=lambda c: -int(c[3:]))
    df["condicao"] = pd.Categorical(df.condicao, ordem, ordered=True)
    df = df.sort_values(["condicao", "id"])
    df["condicao"] = df.condicao.astype(str)
    r = B.resumir(df, FRENTES)
    assert (r.falas == 500).all(), r[r.falas != 500]
    r.to_csv(SAI / f"resumo_{ruido}.csv", index=False)
    B.grafico(r, SAI / f"wer_{ruido}.png", "small")
    import matplotlib.pyplot as plt
    ax = plt.gcf().axes[0]
    ax.set_xlabel(f"Condição (SNR do ruído {ruido} adicionado)")
    ax.set_title(f"Whisper small, laps_test (500 falas), ruído {ruido} (barras = IC 95%)")
    plt.gcf().savefig(SAI / f"wer_{ruido}.png", bbox_inches="tight")
    plt.close("all")
    r.insert(0, "ruido", ruido)
    tabela.append(r)
t = pd.concat(tabela)
for f in ["resumo.csv", "diferencas.csv", "comparacao.png"]:
    shutil.copy(RAIZ / "resultados_unet/test_v2" / f, SAI / f"qualidade_{f}")
print(t.pivot_table(index=["ruido", "condicao"], columns="frente", values="WER", sort=False).round(1).to_string())
print(t[t.frente != "nenhum"][["ruido", "condicao", "frente", "delta_vs_nenhum", "delta_lo", "delta_hi", "efeito"]]
      .round(2).to_string(index=False))
