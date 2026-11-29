"""
gerar_audios_glossario.py: áudios curtos para o slide de glossário da apresentação.

    .venv/bin/python apresentacao/gerar_audios_glossario.py

- ruido_<tipo>.wav: 3 s só de ruído (branco, marrom, babble), mesmo volume (RMS) nos três.
- fala_snr<N>.wav: a mesma fala do laps_dev (a da figura de espectrogramas) com babble a 20, 10 e 0 dB,
  gerada com ruido_det.misturar (o mesmo ruído determinístico do experimento).
Saída: apresentacao/audios/glossario/
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import benchmark_asr as B  # noqa: E402
import edp_lab as L  # noqa: E402
import ruido_det  # noqa: E402

SAIDA = RAIZ / "apresentacao/audios/glossario"
RMS = 0.05


def salvar(nome, x):
    x = np.asarray(x, np.float64)
    x = x * RMS / (np.sqrt(np.mean(x ** 2)) + 1e-12)
    pico = np.abs(x).max()
    if pico > 0.98:
        x = x * 0.98 / pico
    sf.write(SAIDA / nome, x.astype(np.float32), L.SR)
    print(f"  {nome}")


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    falas = B.escolher_falas(str(RAIZ / "data/manifests/lapsbm.csv"), "test", 0, papel="laps_dev",
                             splits=str(RAIZ / "data/manifests/splits_v2.csv"))
    f = falas[(falas.dur_s >= 4) & (falas.dur_s <= 5)].iloc[0]   # mesma regra da figura_espectrogramas.py
    y = sf.read(f.wav, dtype="float32")[0]
    y = y - y.mean()
    pool = [sf.read(r.wav, dtype="float32")[0] for r in falas.itertuples() if r.speaker != f.speaker]
    pool = [p - p.mean() for p in pool]
    print(f"Fala {f.id}: “{f.texto_norm}”")

    rng = np.random.default_rng(0)
    for tipo in ("branco", "marrom", "babble"):
        salvar(f"ruido_{tipo}.wav", L.gerar_ruido(3 * L.SR, tipo, rng, pool))
    for snr in (20, 10, 0):
        mix, med = ruido_det.misturar(y, f.id, "babble", snr, pool=pool)
        salvar(f"fala_snr{snr}.wav", mix)
        print(f"    SNR medido {med:.2f} dB")


if __name__ == "__main__":
    main()
