#!/usr/bin/env bash
# Avaliação final no laps_test (protocolo v2). Rodar UMA vez, com λ = 0,5 congelado no laps_dev.
#   bash rodar_laps_test.sh        (~6-7 h em CPU; progresso em resultados_asr/logs/test_*.log)
set -euo pipefail
cd "$(dirname "$0")"
PY=".venv/bin/python -u"
FRENTES="nenhum pm_seletivo wiener+pm_sel unet mistura"
COMUM="--papel laps_test --por-locutor 0 --modelo small --threads 16 --frentes $FRENTES --lambdas 0.5"
mkdir -p resultados_asr/logs

$PY benchmark_asr.py $COMUM --ruido branco --snrs 20 10 5 0            --saida resultados_asr/test_branco > resultados_asr/logs/test_branco.log 2>&1
$PY benchmark_asr.py $COMUM --ruido babble --snrs 20 10 5 0 --sem-limpo --saida resultados_asr/test_babble > resultados_asr/logs/test_babble.log 2>&1
$PY benchmark_asr.py $COMUM --ruido marrom --snrs 10 5 0    --sem-limpo --saida resultados_asr/test_marrom > resultados_asr/logs/test_marrom.log 2>&1

$PY treino/avaliar.py --papel laps_test --ruidos branco babble marrom --snrs 0 5 10 20 --duracao 0 \
    --lambdas 0.5 --pm-seletivo --saida resultados_unet/test_v2 > resultados_asr/logs/test_qualidade.log 2>&1
echo "FIM $(date)" >> resultados_asr/logs/test_qualidade.log
