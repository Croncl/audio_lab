# Requisitos do enunciado x evidência (M00, 24/11/2026)

Fonte: resumo das orientações do projeto colado pelo aluno (não é o documento original). [L1 parcial]
Prazos: relatório 30/11/2026; apresentação 04/12/2026. Disciplina: Aprendizado Profundo.

| # | Requisito | Classe | Evidência atual | Lacuna |
|---|---|---|---|---|
| 1 | Problema real e beneficiário | obrigatório | Tema: transcrição de fala pt-BR com ruído | Alta: escrever o problema e o recorte (proposta: ASR em pt-BR com ruído e sem GPU) |
| 2 | Escopo delimitado | obrigatório | LapsBM, ruído sintético, Whisper tiny/small, CPU | Baixa |
| 3 | IA efetiva (aprendizado profundo) | obrigatório | U-Net 1,9 M de parâmetros treinada; Whisper+LoRA planejado | Baixa |
| 4 | Dados e infraestrutura documentados | obrigatório | Relatório seção 3; preparar_dados.py; MIT | Média: consolidar em uma seção, com hardware |
| 5 | Ciclo estruturado, avaliação ao longo | obrigatório | Plano M00-M07 | Baixa |
| 6 | Produto funcional | obrigatório | best.pt e scripts soltos | Média-alta: falta CLI único (áudio -> transcrição) |
| 7 | Documentação técnico-científica | obrigatório | RELATORIO.md (seções 1-22) | Média: referências, limitações consolidadas |
| 8 | Apresentação técnica com demonstração | obrigatório | nenhuma | Alta (tarefa do M07, até 04/12) |
| 9 | Resultados e impacto mensuráveis | obrigatório | WER, SNR, STOI, custo em CPU | Média: traduzir em impacto |
| 10 | Publicável / metodologia documentada | recomendado | sementes fixas, IC pareado | Média: L5, L6 |
| 11 | Parceiros e confidencialidade | condicional | não há parceiro | Não se aplica |
| 12 | Evitar desvios de escopo | recomendado | controle FT-limpo x FT-ruído previsto | Escrever o problema antes da técnica |

Não esclarecido pelo enunciado: formato do relatório, tamanho do grupo, métricas exigidas.
