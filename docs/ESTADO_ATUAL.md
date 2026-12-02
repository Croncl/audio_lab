# Estado atual (02/12/2026)

Versão anterior (M00, 24/11) no histórico do Git. Contexto completo e decisões: `docs/contexto/CONTEXTO_MESTRE_v2.md`.

## Entregue
- Relatório final: `docs/RELATORIO_FINAL.docx`, editado direto no Word (o `.md` é a versão de partida; `gerar_docx.py` não sobrescreve sem `--forcar`).
- Apresentação (04/12): `apresentacao/audio_lab_apresentacao.html`, arquivo único e offline. Em 02/12 foi remontada no Linux a partir de `fonte.html` e saiu idêntica, byte a byte, à versão do Git.
- Avaliação final no `laps_test` (28/11, 500 falas, aberto uma vez): `docs/resultados/test_v2/`.
- Demonstração: `demo.py`. Figuras: `docs/figuras/`. Grafo do projeto: `graphify-out/`.

## Ambientes
- A pasta do projeto fica num disco compartilhado entre Windows e Linux. A `.venv` da pasta é a do Windows.
- No Linux, o ambiente fica em `~/.venvs/audio_lab`, com as mesmas versões das bibliotecas principais (README, seção Instalação).
- `rodar_laps_test.sh` aceita outro Python pela variável `PY`.

## Arquivos que não estão no Git
- `resultados_asr/` (transcrições fala a fala) e os `.wav` da apresentação estão no `.gitignore`. Os resumos e as figuras estão no Git.
- Os `.wav` dos slides são recuperados do HTML com `apresentacao/extrair_audios.py`.
- Em 01/12 essas pastas locais foram apagadas por engano. Os áudios foram recuperados do HTML.
- As transcrições originais do `laps_test` se perderam. Os números publicados vêm de `docs/resultados/test_v2/`, que está no Git.

## Reexecução do babble 0 dB (02/12)
O babble a 0 dB foi rodado de novo no Linux (`~/.venvs/audio_lab`), com o mesmo comando do `rodar_laps_test.sh`, para conferir o slide das transcrições vazias. Saída local, fora do Git: `resultados_asr/test/babble_0_reexec_0212/`.
- **WER:** a diferença para `resumo_babble.csv` vai de +0,08 a +0,99 ponto, dentro dos IC 95%. Os efeitos se mantêm: PM seletivo sem diferença clara; Wiener+PM e U-Net pioram; a mistura melhora (Δ −3,5 [−5,3; −1,5] contra −4,3 [−6,2; −2,5] no original).
- **Transcrições vazias (de 500):** mistura 5, sem filtro 19, U-Net 28, PM seletivo 24, Wiener+PM 42. No original eram 6, 16, 21, 20 e 51. A ordem que o slide afirma se mantém: a mistura é a que menos devolve texto vazio.
- **Conclusão:** o Whisper não é determinístico entre execuções e ambientes. A causa provável é o *temperature fallback* do faster-whisper, mas isso não foi verificado. O slide e o relatório mantêm os números da execução original, que é a mesma que gerou os resultados publicados.

## Pendente
- Atualizar o grafo (`/graphify . --update`). O graphify não está instalado no Linux.
