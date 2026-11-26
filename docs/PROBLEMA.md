# Problema

**Problema.** Transcrever automaticamente fala em português brasileiro gravada em ambientes ruidosos (entrevistas, reuniões, aulas, trabalho de campo) quando só se dispõe de CPU, sem GPU nem serviço em nuvem.

**Quem se beneficia.** Estudantes, jornalistas, pesquisadores e pequenas equipes que transcrevem localmente, por custo ou privacidade.

**Por que importa.** Com o Whisper `small`, o WER sobe de 8,5% (limpo) para 38,4% (ruído branco, 0 dB) e 53,8% (babble, 0 dB). Os achados do M00 mostram que realçar o áudio antes não resolve: a U-Net melhora SNR e STOI, mas piora o WER (+16,3 pp com babble a 0 dB).

**Pergunta.** Adaptar o próprio Whisper `tiny` com LoRA e ruído de treino reduz o WER em ruído mais do que realçar antes, e a que custo em CPU?

**Impacto medido.** Queda de WER (pp, IC 95% pareado) frente ao zero-shot e frente ao controle com fine-tuning só em áudio limpo; tempo, RAM e fator tempo real em CPU.

**Recorte.** Fala lida (LapsBM); ruído sintético (branco, rosa, babble no treino; marrom como ruído não visto) e, se houver tempo, gravações reais.

Status: aprovado pelo aluno em 24/11/2026.
