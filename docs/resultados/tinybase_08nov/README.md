# Experimentos de 08/nov (Whisper tiny/base, 700 falas)

Gerados com o pipeline PRÉ-correção do DC: `adicionar_ruido` usava `mean(y^2)` sem remover o DC.
Os rótulos de SNR 20/10/5 são INVÁLIDOS. Só a condição "limpo" é aproveitável:
- WER limpo: tiny 23,0%; base 13,5%.
- Wiener piora o limpo: +3,7 pp (tiny) e +1,7 pp (base); IC exclui 0.

O script `docs/exploracao/benchmark_asr_tinybase.py` depende de `jiwer`, que foi removido do
`requirements.txt`. Para reexecutar: `pip install jiwer`.
