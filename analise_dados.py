"""
analise_dados.py: M01, análise exploratória enxuta. Saídas em docs/resultados/dados/.

    python analise_dados.py

Gera: hist_duracao.png, dc_por_locutor.csv/.png, espectrogramas_mistura.png, espectro_ruidos.png,
snr_medido.csv (tabela do SNR real) e resumo_dados.txt.
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import soundfile as sf
from scipy.signal import welch

import edp_lab as L
from ruido_det import SNR_AVALIACAO, misturar

SR = 16000
TIPOS = ("branco", "rosa", "marrom", "babble")


def ler(wav, seg=None):
    y, sr = sf.read(wav, dtype="float32")
    assert sr == SR, f"{wav}: {sr} Hz"
    return y[: int(seg * SR)] if seg else y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--splits", default="data/manifests/splits_v2.csv")
    ap.add_argument("--cetuc", default="data/manifests/cetuc.csv")
    ap.add_argument("--lapsbm", default="data/manifests/lapsbm.csv")
    ap.add_argument("--saida", default="docs/resultados/dados")
    ap.add_argument("--n-falas", type=int, default=20, help="falas de laps_dev na tabela de SNR")
    a = ap.parse_args()
    out = Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)

    man = pd.concat([pd.read_csv(a.cetuc), pd.read_csv(a.lapsbm)])[["id", "wav", "dur_s"]]
    sp = pd.read_csv(a.splits).merge(man, on="id")
    txt = []

    # 1. duração
    fig, ax = plt.subplots(figsize=(7, 3.8))
    for papel, g in sp.groupby("papel"):
        ax.hist(g.dur_s, bins=30, alpha=0.55, label=f"{papel} (n={len(g)})")
    ax.set_xlabel("Duração (s)")
    ax.set_ylabel("Falas")
    ax.set_title("Duração das falas por papel")
    ax.legend()
    fig.savefig(out / "hist_duracao.png", bbox_inches="tight")
    txt.append(sp.groupby("papel").dur_s.describe().round(2).to_string())

    # 2. DC/desvio por locutor (até 5 falas por locutor)
    linhas = []
    for spk, g in sp.groupby("speaker"):
        v = []
        for w in g.sort_values("id").wav.head(5):
            y = ler(w).astype(np.float64)
            v.append(abs(y.mean()) / (y.std() + 1e-12))
        linhas.append(dict(speaker=spk, papel=g.papel.iloc[0], dc_desvio=float(np.mean(v))))
    dc = pd.DataFrame(linhas).sort_values(["papel", "speaker"])
    dc.to_csv(out / "dc_por_locutor.csv", index=False)
    fig, ax = plt.subplots(figsize=(11, 3.8))
    ax.bar(range(len(dc)), dc.dc_desvio, color=dc.papel.map({"lora_train": "#2a78d6", "lora_dev": "#1baf7a",
                                                             "laps_dev": "#eda100", "laps_test": "#eb6834"}))
    ax.set_xticks(range(len(dc)), dc.speaker, rotation=90, fontsize=6)
    ax.set_ylabel("|média| / desvio")
    ax.set_title("DC por locutor (azul lora_train, verde lora_dev, amarelo laps_dev, laranja laps_test)")
    fig.savefig(out / "dc_por_locutor.png", bbox_inches="tight")
    txt.append("\nDC/desvio por papel (média de locutores):\n" + dc.groupby("papel").dc_desvio.agg(["mean", "max"]).round(2).to_string())

    # pool de babble: outros locutores de laps_dev, ordem estável por id
    dev = sp[sp.papel == "laps_dev"].sort_values("id").reset_index(drop=True)

    def pool_para(spk):
        g = dev[dev.speaker != spk].iloc[::4]
        return [ler(w).astype(np.float64) - ler(w).astype(np.float64).mean() for w in g.wav]

    # 3. espectrogramas: fala limpa e 4 misturas a 10 dB
    f0 = dev.iloc[0]
    y = ler(f0.wav, 4.0)
    y = (y - y.mean()).astype(np.float32)
    ref = L.stft(y).ref
    fig, axs = plt.subplots(1, 5, figsize=(22, 4), sharey=True)
    im = L._spec(axs[0], L.espec_db_de_sinal(y, ref), titulo="Limpo (sem DC)")
    pool = pool_para(f0.speaker)
    for ax, t in zip(axs[1:], TIPOS):
        mix, med = misturar(y, f0.id, t, 10, pool=pool)
        L._spec(ax, L.espec_db_de_sinal(mix, ref), titulo=f"{t}, 10 dB (medido {med:.2f})")
    fig.colorbar(im, ax=axs, label="dB", pad=0.01)
    fig.savefig(out / "espectrogramas_mistura.png", bbox_inches="tight")

    # 4. espectro médio de cada ruído (potência 1, 20 s)
    rng = np.random.default_rng(0)
    fig, ax = plt.subplots(figsize=(7.5, 4))
    for t in TIPOS:
        r = L.gerar_ruido(20 * SR, t, rng, pool)
        r = (r - r.mean()) / r.std()
        f, p = welch(r, SR, nperseg=1024)
        ax.plot(f, 10 * np.log10(p + 1e-20), label=t)
    ax.set_xlabel("Frequência (Hz)")
    ax.set_ylabel("Densidade espectral (dB, potência total 1)")
    ax.set_title("Espectro médio de cada ruído")
    ax.legend()
    fig.savefig(out / "espectro_ruidos.png", bbox_inches="tight")

    # 5. SNR real medido (levanta erro se |erro| > 0,05 dB)
    linhas = []
    for r in dev.head(a.n_falas).itertuples():
        yy = ler(r.wav)
        pl = pool_para(r.speaker)
        for t in TIPOS:
            for s in [x for x in SNR_AVALIACAO if x != "limpo"]:
                _, med = misturar(yy, r.id, t, s, pool=pl)
                linhas.append(dict(id=r.id, tipo=t, snr_pedido=s, snr_medido=round(med, 4), erro=round(med - s, 4)))
    tab = pd.DataFrame(linhas)
    tab.to_csv(out / "snr_medido.csv", index=False)
    resumo = tab.groupby(["tipo", "snr_pedido"]).erro.agg(["mean", "min", "max"]).round(4)
    txt.append(f"\nSNR medido: {len(tab)} misturas, erro absoluto máximo {tab.erro.abs().max():.4f} dB\n" + resumo.to_string())
    (out / "resumo_dados.txt").write_text("\n".join(txt), encoding="utf-8")
    print("\n".join(txt))
    print(f"\nSalvo em {out.resolve()}")


if __name__ == "__main__":
    main()
