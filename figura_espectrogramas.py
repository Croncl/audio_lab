"""
figura_espectrogramas.py: espectrogramas de UMA fala do laps_dev (limpo, ruidoso e após cada técnica),
na MESMA escala de cor, com a transcrição do Whisper e o WER da fala em cada painel.

    .venv/bin/python figura_espectrogramas.py --ruido babble --snr 0
    .venv/bin/python figura_espectrogramas.py --ruido branco --snr 5

Exemplo ilustrativo: a conclusão vem das 500 falas do laps_test, não desta figura.
Regra de escolha da fala (fixa, sem olhar resultados): a primeira fala do laps_dev, em ordem de id,
com duração entre 4 e 5 s. O processamento é o mesmo do benchmark (benchmark_asr.aplicar_frente).
Saída: docs/figuras/espectrogramas_<ruido><snr>.png
"""
import argparse
import sys
import textwrap
from pathlib import Path

import numpy as np
import soundfile as sf

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "treino"))
import benchmark_asr as B  # noqa: E402
import edp_lab as L  # noqa: E402
import ruido_det  # noqa: E402
from textutil import normalizar_texto  # noqa: E402

PAINEIS = [("limpo", "Limpo (referência)"), ("ruidoso", "Com ruído, sem filtro"), ("calor", "EDP: equação do calor"),
           ("pm_seletivo", "EDP: Perona-Malik seletivo"), ("wiener+pm_sel", "Wiener + PM seletivo"),
           ("unet", "U-Net"), ("mistura@0.5", "Mistura 0,5·U-Net + 0,5·original")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ruido", default="babble", choices=["branco", "babble", "marrom"])
    ap.add_argument("--snr", type=float, default=0)
    ap.add_argument("--saida", default=str(RAIZ / "docs/figuras"))
    ap.add_argument("--paineis", action="store_true", help="também salva um PNG por painel (para os slides)")
    a = ap.parse_args()

    falas = B.escolher_falas(str(RAIZ / "data/manifests/lapsbm.csv"), "test", 0, papel="laps_dev",
                             splits=str(RAIZ / "data/manifests/splits_v2.csv"))
    f = falas[(falas.dur_s >= 4) & (falas.dur_s <= 5)].iloc[0]
    y = sf.read(f.wav, dtype="float32")[0]
    y = y - y.mean()
    pool = [sf.read(r.wav, dtype="float32")[0] for r in falas.itertuples() if r.speaker != f.speaker]
    pool = [p - p.mean() for p in pool]
    yr, snr_med = ruido_det.misturar(y, f.id, a.ruido, a.snr, pool=pool)
    print(f"Fala {f.id} ({f.dur_s:.2f} s) | {a.ruido} {a.snr:g} dB (medido {snr_med:.2f})")

    from modelo import carregar
    B.CFG["unet"] = carregar(str(RAIZ / "modelos/unet_v1/best.pt"), "cpu")[0]
    cache = {}
    sinais = {"limpo": y, "ruidoso": yr,
              "calor": L.igualar_nivel(yr, L.aplicar_edp(yr, "calor", D=0.2, n_iter=3)["y_out"])}
    for fr in ("pm_seletivo", "wiener+pm_sel", "unet", "mistura@0.5"):
        sinais[fr] = B.aplicar_frente(yr, fr, cache)

    modelo, _ = B.carregar_modelo("small", "cpu", 8)
    ref = f.texto_norm.split()
    txt = {}
    for k, s in sinais.items():
        segs, _ = modelo.transcribe(s, language="pt", beam_size=5, condition_on_previous_text=False,
                                    without_timestamps=True)
        hip = normalizar_texto(" ".join(x.text.strip() for x in segs))
        txt[k] = (hip, 100 * B.dist_edicao(ref, hip.split()) / len(ref))
        print(f"  {k:14s} WER {txt[k][1]:5.1f}% | {hip}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    E = L.stft(y)                                  # referência de 0 dB comum: máximo do limpo
    vmax, vmin = 0, -80
    fig, axs = plt.subplots(4, 2, figsize=(13, 17))
    fig.subplots_adjust(hspace=0.75, wspace=0.15)
    axs = axs.ravel()
    for ax, (k, rot) in zip(axs, PAINEIS):
        S = L.espec_db_de_sinal(sinais[k], E.ref)
        t = np.arange(S.shape[1]) * L.HOP / L.SR
        fq = np.arange(S.shape[0]) * L.SR / L.N_FFT / 1000
        im = ax.pcolormesh(t, fq, S, vmin=vmin, vmax=vmax, cmap="magma", shading="auto")
        ax.grid(False)
        hip, wer = txt[k]
        ax.set_title(f"{rot}\nWER desta fala: {wer:.0f}%", fontsize=11, loc="left")
        ax.set_ylabel("kHz")
        ax.set_xlabel("tempo (s)", fontsize=9)
        ax.text(0, -0.22, "\n".join(textwrap.wrap(f"Whisper: “{hip or '(nada transcrito)'}”", 58)),
                fontsize=9.5, va="top", transform=ax.transAxes)
    axs[-1].axis("off")
    axs[-1].text(0, 0.75, "\n".join(textwrap.wrap(f"Frase correta: “{f.texto_norm}”", 55)), fontsize=11,
                 transform=axs[-1].transAxes)
    axs[-1].text(0, 0.35, f"Fala {f.id.split('/')[-2]} (laps_dev)\nRuído {a.ruido}, SNR {a.snr:g} dB\n"
                 "Mesma escala de cor em todos os painéis.\nExemplo ilustrativo.", fontsize=10,
                 transform=axs[-1].transAxes)
    fig.colorbar(im, ax=axs.tolist(), shrink=0.4, label="dB (0 = máximo do limpo)")
    out = Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    arq = out / f"espectrogramas_{a.ruido}{a.snr:g}.png"
    fig.savefig(arq, dpi=130, bbox_inches="tight")
    print(f"Salvo em {arq}")
    plt.close(fig)

    if a.paineis:  # um PNG por painel, largo e com letra grande, para slides em projetor
        pasta = out / f"espectrogramas_{a.ruido}{a.snr:g}_paineis"
        pasta.mkdir(exist_ok=True)
        for k, _ in PAINEIS:
            S = L.espec_db_de_sinal(sinais[k], E.ref)
            t = np.arange(S.shape[1]) * L.HOP / L.SR
            fq = np.arange(S.shape[0]) * L.SR / L.N_FFT / 1000
            fg, ax = plt.subplots(figsize=(5.2, 2.6))
            ax.pcolormesh(t, fq, S, vmin=vmin, vmax=vmax, cmap="magma", shading="auto")
            ax.grid(False)
            ax.set_ylabel("kHz", fontsize=15)
            ax.set_xlabel("tempo (s)", fontsize=14)
            ax.tick_params(labelsize=14)
            fg.savefig(pasta / f"{k.replace('@', '_').replace('+', '_')}.png", dpi=110, bbox_inches="tight")
            plt.close(fg)
        fg, ax = plt.subplots(figsize=(6, 0.35))
        fg.colorbar(im, cax=ax, orientation="horizontal").set_label("dB (0 = máximo do limpo)", fontsize=13)
        ax.tick_params(labelsize=12)
        fg.savefig(pasta / "escala.png", dpi=110, bbox_inches="tight")
        plt.close(fg)
        print(f"Painéis em {pasta}")


if __name__ == "__main__":
    main()
