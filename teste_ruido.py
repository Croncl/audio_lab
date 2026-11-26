"""teste_ruido.py: critérios do M01 para o gerador de ruído.

    python teste_ruido.py
1) SNR real = pedido +-0,05 dB em 100 misturas (4 tipos x 5 SNRs x 5 sinais, com DC).
2) mesmo (id, tipo, SNR) -> mesmo ruído, também em OUTRO processo Python.
"""
import hashlib
import subprocess
import sys

import numpy as np

import edp_lab as L
from ruido_det import misturar

TIPOS = ("branco", "rosa", "marrom", "babble")
SNRS = (20, 10, 5, 0, -5)


def sinais(n=5):
    out = []
    for k in range(n):
        y = L.audio_sintetico(duracao=4.0, seed=k).astype(np.float64) * (0.2 + 0.2 * k) + 0.3 * (k + 1)  # DC grande
        out.append(y)
    return out


def pool_estavel():
    return [L.audio_sintetico(duracao=3.0, seed=100 + j).astype(np.float64) for j in range(8)]


def hash_mistura():
    y = sinais(1)[0]
    mix, _ = misturar(y, "lapsbm/test/X/fala1", "babble", 10, pool=pool_estavel())
    return hashlib.sha256(mix.tobytes()).hexdigest()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--hash":
        print(hash_mistura())
        sys.exit()
    pool, n, pior = pool_estavel(), 0, 0.0
    for i, y in enumerate(sinais()):
        for t in TIPOS:
            for s in SNRS:
                _, med = misturar(y, f"teste/{i}", t, s, pool=pool)   # levanta ValueError se fora de 0,05 dB
                pior = max(pior, abs(med - s))
                n += 1
    print(f"OK 1: {n} misturas, pior desvio de SNR = {pior:.4f} dB (limite 0,05)")
    h0 = hash_mistura()
    h1 = subprocess.run([sys.executable, __file__, "--hash"], capture_output=True, text=True, check=True).stdout.strip()
    assert h0 == h1, "mistura difere entre processos"
    print("OK 2: mesma mistura em outro processo (sha256 igual)")
