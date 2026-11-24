# Estado atual (M00, 24/11/2026)

## Implementado e reproduzido [F]
- STFT, EDPs (calor, Perona-Malik, PM seletivo, PM vales), Wiener, combinações (edp_lab.py, run_lab.py)
- Preparo de dados FalaBrasil (preparar_dados.py, textutil.py); LapsBM baixado de novo nesta máquina
- Benchmark de ASR com faster-whisper e IC pareado (benchmark_asr.py)
- U-Net de máscara, 1.942.289 parâmetros (treino/), modelos/unet_v1/best.pt (época 25)
- Relatório docs/RELATORIO.md, seções 1-22
- Reprodução: ver docs/resultados/m00_reproducao.md

## Não existe [F]
- atualizar_repro.py, requirements-lock.txt, verificar_ambiente.py, teste_real.py, seção 23 do relatório (L3)
- Script que gerou as tabelas 5.1-5.3 do relatório (L6); outputs_qualidade* têm só o locutor F004
- Ruído real (L4); fine-tuning do Whisper; harness HF; divisão dev/test do LapsBM

## Restrições
- Relatório 30/11; apresentação 04/12; ~6 h de treino em CPU; sem GPU utilizável (Radeon 780M não usada)
- Dados: só LapsBM em data/ (CETUC: 1 locutor dev baixado para o teste rápido, se concluído)
- Números pré-DC (tinybase_08nov, asr_small_3frentes_obsoleto): inválidos, marcados com README

## Próxima tarefa autorizada
M01 enxuto: escrever o problema, dividir LapsBM em dev/test, checar vazamento de frases. Em seguida M03
(medir o custo do LoRA em 20 passos) antes de qualquer treino.
