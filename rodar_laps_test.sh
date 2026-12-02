#!/usr/bin/env bash
# Avaliação final no laps_test (protocolo v2). λ = 0,5 congelado no laps_dev.
# Cada condição (ruído × SNR) roda num processo próprio e grava em resultados_asr/test/<ruido>_<cond>/.
# Se cair, rodar de novo: as condições já concluídas (com resumo_small.csv) são puladas.
#
# Iniciar desacoplado do editor e sem deixar o computador suspender:
#   setsid nohup systemd-inhibit --what=sleep:idle:handle-lid-switch --who=audio_lab --why="laps_test" \
#       bash rodar_laps_test.sh > resultados_asr/logs/test_runner.log 2>&1 &
# Acompanhar: tail -f resultados_asr/logs/test_*.log
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-.venv/bin/python} -u"   # outro ambiente: PY=~/.venvs/audio_lab/bin/python bash rodar_laps_test.sh
FRENTES="nenhum pm_seletivo wiener+pm_sel unet mistura"
COMUM="--papel laps_test --por-locutor 0 --modelo small --threads 16 --frentes $FRENTES --lambdas 0.5"
mkdir -p resultados_asr/logs resultados_asr/test

rodar() {   # rodar <ruido> <cond>   (cond = limpo ou um SNR)
    local ruido=$1 cond=$2 nome="$1_$2" args
    if [ -f "resultados_asr/test/$nome/resumo_small.csv" ]; then echo "pula $nome (já feito)"; return; fi
    if [ "$cond" = limpo ]; then args="--snrs"; else args="--snrs $cond --sem-limpo"; fi
    echo "$(date +%H:%M) inicia $nome"
    $PY benchmark_asr.py $COMUM --ruido "$ruido" $args --saida "resultados_asr/test/$nome" \
        > "resultados_asr/logs/test_$nome.log" 2>&1
    echo "$(date +%H:%M) fim $nome"
}

rodar branco limpo
for snr in 20 10 5 0; do rodar branco $snr; done
for snr in 20 10 5 0; do rodar babble $snr; done
for snr in 10 5 0; do rodar marrom $snr; done

if [ ! -f resultados_unet/test_v2/resumo.csv ]; then
    echo "$(date +%H:%M) inicia qualidade"
    $PY treino/avaliar.py --papel laps_test --ruidos branco babble marrom --snrs 0 5 10 20 --duracao 0 \
        --lambdas 0.5 --pm-seletivo --saida resultados_unet/test_v2 > resultados_asr/logs/test_qualidade.log 2>&1
fi
echo "$(date +%H:%M) FIM"
