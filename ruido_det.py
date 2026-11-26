"""
ruido_det.py: ruído determinístico por (id da fala, tipo, SNR), com SNR real medido e verificado.

    mix, snr_medido = misturar(y, "lapsbm/test/LapsBM-F004/LapsBM_0061", "branco", 10)

- Semente = zlib.crc32("id|tipo|snr"): estável entre execuções e máquinas (o hash() do Python não é).
- O DC é removido do sinal e do ruído antes de escalar (lição D2/D3 do relatório, seção 14).
- Falha (ValueError) se |SNR medido - SNR pedido| > 0,05 dB.
- babble: `pool` = lista de arrays (outros locutores, DC removido). A ORDEM do pool faz parte do
  determinismo: o chamador deve montá-lo em ordem estável (por exemplo, ids ordenados).
Reaproveita edp_lab.gerar_ruido (branco, rosa 1/f, marrom 1/f², babble de 6 falas).
"""
import zlib

import numpy as np

import edp_lab as L

TIPOS_TREINO = ("branco", "rosa", "babble")
TIPOS_NAO_VISTOS = ("marrom",)
SNR_TREINO = (-5.0, 20.0)          # uniforme
SNR_AVALIACAO = ("limpo", 20, 10, 5, 0)
TOL_DB = 0.05


def semente(id_fala, tipo, snr):
    return zlib.crc32(f"{id_fala}|{tipo}|{float(snr):g}".encode("utf-8"))


def snr_real(y, mix):
    y = np.asarray(y, np.float64)
    e = np.asarray(mix, np.float64) - y
    return float(10 * np.log10(np.sum(y ** 2) / np.sum(e ** 2)))


def misturar(y, id_fala, tipo, snr, pool=None, tol=TOL_DB):
    """Retorna (mistura float32, SNR medido). `y` é devolvido sem DC dentro da mistura."""
    y = np.asarray(y, np.float64)
    y = y - y.mean()
    rng = np.random.default_rng(semente(id_fala, tipo, snr))
    r = L.gerar_ruido(len(y), tipo, rng, pool)
    r = r - r.mean()
    r = r * np.sqrt(np.mean(y ** 2) / 10 ** (snr / 10) / (np.mean(r ** 2) + 1e-30))
    mix = (y + r).astype(np.float32)
    medido = snr_real(y.astype(np.float32), mix)
    if abs(medido - snr) > tol:
        raise ValueError(f"SNR pedido {snr:g} dB, medido {medido:.3f} dB ({id_fala}, {tipo})")
    return mix, medido
