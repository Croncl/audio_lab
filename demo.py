"""
demo.py: demonstração do Audio Lab. Grava ou carrega uma fala, opcionalmente adiciona ruído controlado,
e compara a transcrição do Whisper sem filtro, com a U-Net e com a mistura (0,5·U-Net + 0,5·original).

    .venv/bin/python demo.py minha_fala.wav
    .venv/bin/python demo.py minha_fala.wav --ruido babble --snr 5 --referencia "frase que eu disse"
    .venv/bin/python demo.py --gravar 6 --ruido branco --snr 5        # requer sounddevice

Saída em demo_saida/: um .wav por versão (para ouvir) e espectrogramas.png (mesma escala de cor).
Tudo roda local, em CPU. O babble da demo usa falas do laps_dev (nunca do laps_test).
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "treino"))
import benchmark_asr as B  # noqa: E402
import edp_lab as L  # noqa: E402
import ruido_det  # noqa: E402
from textutil import normalizar_texto  # noqa: E402

VERSOES = [("nenhum", "Sem filtro"), ("unet", "U-Net"), ("mistura@0.5", "Mistura 0,5")]


def ler_com_av(caminho):
    """Lê qualquer formato que o FFmpeg do PyAV entende (ex.: .m4a de celular) e devolve 16 kHz mono float32."""
    import av
    rs = av.AudioResampler(format="flt", layout="mono", rate=L.SR)
    partes = []
    with av.open(str(caminho)) as c:
        for quadro in c.decode(audio=0):
            partes += [q.to_ndarray().ravel() for q in rs.resample(quadro)]
    partes += [q.to_ndarray().ravel() for q in rs.resample(None)]
    return np.concatenate(partes).astype(np.float32)


def gravar(seg, destino):
    """Grava do microfone padrão: sounddevice, se instalado; senão pw-record (PipeWire, já vem no Debian)."""
    input(f"Pressione ENTER e fale por {seg:g} s...")
    try:
        import sounddevice as sd
        y = sd.rec(int(seg * L.SR), samplerate=L.SR, channels=1, dtype="float32")
        sd.wait()
        return y[:, 0]
    except ImportError:
        import subprocess
        subprocess.run(["timeout", f"{seg:g}", "pw-record", "--rate", str(L.SR), "--channels", "1",
                        "--format", "s16", str(destino)], check=False)
        y, sr = sf.read(destino, dtype="float32")
        if y.ndim > 1:
            y = y.mean(axis=1)
        if len(y) < 0.5 * L.SR:
            raise SystemExit("Gravação vazia: confira o microfone padrão (pactl info | grep 'Default Source').")
        return y


def pool_babble(n=40):
    falas = B.escolher_falas(str(RAIZ / "data/manifests/lapsbm.csv"), "test", 0, papel="laps_dev",
                             splits=str(RAIZ / "data/manifests/splits_v2.csv"))
    return [(lambda x: x - x.mean())(sf.read(w, dtype="float32")[0]) for w in falas.wav[:n]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio", nargs="?", help="arquivo de áudio (qualquer taxa; convertido para 16 kHz mono)")
    ap.add_argument("--gravar", type=float, metavar="SEG", help="grava SEG segundos do microfone")
    ap.add_argument("--ruido", choices=["branco", "babble", "marrom"], help="adiciona ruído controlado")
    ap.add_argument("--snr", type=float, default=5.0)
    ap.add_argument("--referencia", help="frase correta, para calcular o WER")
    ap.add_argument("--modelo", default="small")
    ap.add_argument("--saida", default=str(RAIZ / "demo_saida"))
    a = ap.parse_args()
    if not a.audio and not a.gravar:
        ap.error("passe um arquivo de áudio ou --gravar SEG")

    out = Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    if a.gravar:
        y = gravar(a.gravar, out / "gravacao.wav")
        origem = f"gravação de {a.gravar:g} s"
    else:
        import librosa
        try:
            y = librosa.load(a.audio, sr=L.SR, mono=True)[0].astype(np.float32)
        except Exception:  # .m4a/.aac/.mp4 de celular: decodifica com PyAV (dependência do faster-whisper)
            y = ler_com_av(a.audio)
        origem = a.audio
    y = y - y.mean()
    sf.write(out / "0_original.wav", y, L.SR)

    if a.ruido:
        y, snr = ruido_det.misturar(y, "demo", a.ruido, a.snr, pool=pool_babble() if a.ruido == "babble" else None)
        origem += f" + ruído {a.ruido} a {snr:.1f} dB"
    print(f"Entrada: {origem} ({len(y) / L.SR:.1f} s)\n")

    from modelo import carregar
    B.CFG["unet"] = carregar(str(RAIZ / "modelos/unet_v1/best.pt"), "cpu")[0]
    modelo, _ = B.carregar_modelo(a.modelo, "cpu", 8)
    ref = normalizar_texto(a.referencia).split() if a.referencia else None

    cache, sinais = {}, {}
    for i, (k, rot) in enumerate(VERSOES, 1):
        t0 = time.perf_counter()
        s = B.aplicar_frente(y, k, cache)
        t_realce = time.perf_counter() - t0
        t0 = time.perf_counter()
        segs, _ = modelo.transcribe(s, language="pt", beam_size=5, condition_on_previous_text=False,
                                    without_timestamps=True)
        texto = " ".join(x.text.strip() for x in segs)
        t_asr = time.perf_counter() - t0
        sinais[k] = s
        sf.write(out / f"{i}_{k.replace('@', '_')}.wav", s, L.SR)
        wer = ""
        if ref:
            hip = normalizar_texto(texto).split()
            wer = f" | WER {100 * B.dist_edicao(ref, hip) / len(ref):.0f}%"
        print(f"[{rot}] realce {t_realce:.2f} s, Whisper {t_asr:.1f} s{wer}\n    “{texto}”\n")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ref_db = L.stft(sinais["nenhum"]).ref
    fig, axs = plt.subplots(1, len(VERSOES), figsize=(5 * len(VERSOES), 3.8), sharey=True)
    for ax, (k, rot) in zip(axs, VERSOES):
        S = L.espec_db_de_sinal(sinais[k], ref_db)
        t = np.arange(S.shape[1]) * L.HOP / L.SR
        fq = np.arange(S.shape[0]) * L.SR / L.N_FFT / 1000
        ax.pcolormesh(t, fq, S, vmin=-80, vmax=0, cmap="magma", shading="auto")
        ax.grid(False)
        ax.set_title(rot)
        ax.set_xlabel("tempo (s)")
    axs[0].set_ylabel("kHz")
    fig.tight_layout()
    fig.savefig(out / "espectrogramas.png", dpi=120)
    print(f"Áudios e figura em {out.resolve()}")


if __name__ == "__main__":
    main()
