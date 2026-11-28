#!/usr/bin/env bash
# Vigia do laps_test: a cada 5 min, se rodar_laps_test.sh não estiver rodando e ainda não houver FIM,
# relança (as condições concluídas são puladas). No máximo 3 relançamentos, para não repetir uma falha em laço.
#   setsid nohup bash vigia_laps_test.sh > /dev/null 2>&1 < /dev/null &
cd "$(dirname "$0")"
LOG=resultados_asr/logs/vigia.log
RUN=resultados_asr/logs/test_runner.log
n=0
echo "$(date '+%d/%m %H:%M') vigia iniciado" >> $LOG
while ! grep -q "FIM" $RUN 2>/dev/null; do
    if ! pgrep -f "bash rodar_laps_test.sh" > /dev/null; then
        if [ $n -ge 3 ]; then echo "$(date '+%d/%m %H:%M') 3 relançamentos; desisto" >> $LOG; exit 1; fi
        n=$((n + 1))
        echo "$(date '+%d/%m %H:%M') benchmark parado; relançando ($n/3)" >> $LOG
        setsid nohup systemd-inhibit --what=sleep:idle:handle-lid-switch --who=audio_lab --why="laps_test" \
            bash rodar_laps_test.sh >> $RUN 2>&1 < /dev/null &
    fi
    sleep 300
done
echo "$(date '+%d/%m %H:%M') FIM detectado; vigia encerrado" >> $LOG
