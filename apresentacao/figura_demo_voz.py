"""
figura_demo_voz.py: espectrogramas do slide "Demonstração com a minha voz" (sem ruído, sem filtro, U-Net, mistura).

    python apresentacao/figura_demo_voz.py

Entrada: apresentacao/audios/voz/*.wav (saídas do demo.py; recuperáveis do HTML com extrair_audios.py).
Saída: docs/figuras/demo_voz_ruido_real.png
Escala: 0 dB = máximo de cada gravação. A sem ruído é outra tomada, com volume próprio; as três versões
com ruído usam a referência do sem filtro (como no demo.py), então são comparáveis entre si.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import edp_lab as L  # noqa: E402

PAINEIS = [("0_silencio", "Sem ruído"), ("1_nenhum", "Sem filtro"), ("2_unet", "U-Net"), ("3_mistura_0.5", "Mistura 0,5")]

sinais = {k: sf.read(RAIZ / f"apresentacao/audios/voz/{k}.wav", dtype="float32")[0] for k, _ in PAINEIS}
ref = {"0_silencio": L.stft(sinais["0_silencio"]).ref}
ref.update({k: L.stft(sinais["1_nenhum"]).ref for k, _ in PAINEIS[1:]})

fig, axs = plt.subplots(1, 4, figsize=(20, 3.8), sharey=True)
for ax, (k, rot) in zip(axs, PAINEIS):
    S = L.espec_db_de_sinal(sinais[k], ref[k])
    t = np.arange(S.shape[1]) * L.HOP / L.SR
    fq = np.arange(S.shape[0]) * L.SR / L.N_FFT / 1000
    im = ax.pcolormesh(t, fq, S, vmin=-80, vmax=0, cmap="magma", shading="auto")
    ax.grid(False)
    ax.set_title(rot, fontsize=14, fontweight="bold")
    ax.set_xlabel("tempo (s)")
axs[0].set_ylabel("kHz")
fig.tight_layout()
saida = RAIZ / "docs/figuras/demo_voz_ruido_real.png"
fig.savefig(saida, dpi=120)
print(f"Gerado {saida}")
