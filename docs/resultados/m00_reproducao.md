# Reprodução do estado atual (M00, 24/11/2026)

Ambiente: Linux, Python 3.12 (uv), torch CPU, 16 threads, 41 GB de RAM, sem GPU utilizável.

| Teste | Resultado |
|---|---|
| run_lab.py --sintetico | OK |
| treinar.py --teste-rapido (saída em /tmp, best.pt intocado) | OK, 1.942.289 parâmetros |
| avaliar.py, 35 locutores, branco 0 e 10 dB | diferença 0,0000 em SNR, LSD e STOI vs docs/resultados/unet/resumo.csv |
| benchmark_asr.py small, 70 falas | limpo: nenhum 8,0 / unet 7,0; 10 dB: nenhum 13,0 / unet 13,4 |

ASR vs publicado (asr_v3_branco.csv): desvios de 0,4 a 0,5 pp (dentro de ±1 pp). Em limpo, a U-Net
fica ~1 pp melhor, com IC [-2,4; +0,1] (publicado: IC quase tocando 0). Causa provável [I]: versões de
faster-whisper/ctranslate2/CPU.

Custos medidos: avaliar.py completo em 15 s; ASR small int8 em 3,4 min para 22 min de áudio (0,15x).
Evidências: docs/resultados/m00_reproducao/*.csv
