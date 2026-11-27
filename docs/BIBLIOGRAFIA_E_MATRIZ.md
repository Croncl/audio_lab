# BIBLIOGRAFIA_E_MATRIZ.md — Módulo MB (leitura dos PDFs e matriz bibliográfica)
Projeto: edp_audio_lab · Fonte: texto OCR dos PDFs · Data: 2026-11-24 · Revisado em 2026-11-26 (seções 0, 6, 7, 8 e 9)

Convenção: [F] verificado no texto do PDF (OCR) · [I] inferência · [H] hipótese · [P] proposta · [L] lacuna.
"[F]" aqui significa: lido no texto OCR do PDF. O OCR pode errar números; conferir nas tabelas antes de citar.
Os rótulos D9, P4, R4 e M04 são os do `CONTEXTO_MESTRE.md` (D9: conclusão central; P4: ruído de treino do LoRA; R4: LapsBM é fala lida; M04: treinos limpo vs ruído). O mapeamento com a literatura está na seção 0.

Status do MB frente ao `PROMPT_MB_bibliografia.md`: **concluído com pendências**. Falta o 089 (Fase 1), a página de origem dos números e a Fase 2 completa (039, 046, 013, 052, 057, 099), exigida só antes do M07.

---------------------------------------------------------------------
## 0. Ressalvas e mapeamento de rótulos

**Troca por 097.** Não recomendada. O contexto mestre fixou 097 e 063 como fora da seleção, e o 097 só foi visto em nota secundária (abstract). Manter os 10 artigos e citar o 097 apenas como trabalho futuro, se o usuário não o recolocar. Reservas 099 e 037: ver seção 2.

| Rótulo | O que é | O que a literatura lida sustenta |
|---|---|---|
| D9 | Melhorar SNR/STOI não implica reduzir WER | 054 e 091, de forma direta |
| P4 | Ruído de treino do LoRA: branco, rosa, babble | 100 (só branco, ganho modesto), 066 (Mixer), 036 (babble como ruído de avaliação). O 055 usa augmentation adversarial, não ruído acústico, e não apoia o P4 |
| R4 | LapsBM é fala lida | 059 e 068 |
| M04 | Treinos limpo vs ruído | 080 (replay contra esquecimento). Nenhum PDF traz o controle FT só limpo (H3) |

---------------------------------------------------------------------
## 1. Tabela-resumo (1 linha por artigo)

| PDF | Autores, ano | Modelo/técnica | Dados | Resultado-chave | Sustenta | Confiança |
|---|---|---|---|---|---|---|
| 054 | Wang, Zhao, Qian, ICASSP 2025 | Módulo leve de supressão de distorção (DS) entre realce e ASR; Whisper tiny/medium/large | CHiME-4 real (EN); Mandarim próprio | Whisper tiny, CHiME-4 eval: ruidoso 35,03 → realce BSRNN 40,91 (pior) → +OA 26,24 → +DS 24,15 | Central (realce em cascata), H1, relatório | [F] |
| 085 | Liu & Qu, AINIT 2024 | Whisper Large-v2: FT completo, adapter, LoRA (r=32, α=64) | Fleurs, 7 idiomas, <10 h treino cada | WER médio 40,39 → FT 17,39 / adapter 19,02 / LoRA 21,40 | M03, H1 | [F] |
| 100 | Rijal et al., ICECCME 2025 | FT completo de Whisper tiny a medium + ruído branco | Nepalês, 33,97 h brutas, 42,9 h com augmentation | Tiny, Fleurs: 101,8 → 68,5; augmentation no tiny não ajudou (81,87 → 83,24) | H1, H3 (limite) | [F] |
| 055 | Chien & Sun, APSIPA 2024 | Adapter + augmentation adversarial; wav2vec2.0/HuBERT congelados | Common Voice TR (3478 falas), LibriSpeech 100 h | CV: 35,5 → 31,7 (wav2vec2); 51,3 → 47,8 (HuBERT) | M03 (adapter), augmentation | [F] |
| 080 | Kwok, Yip, Chng, IALP 2024 | Regularização em 2 estágios (MAS → ER); Whisper small/large-v2 | Common Voice, 10 h por idioma | FT sem regularização: alemão 14,00 → >100 % (esquecimento) | H2 | [F] |
| 066 | Niu, Qu, Chen, Hu, ICAICE 2024 | LoRA (r=4) + Mixer (mistura de features e perdas) | DiPCo (campo distante) | Small: zero-shot 46,98 · LoRA 52,65 · Mixer 49,15 (ambos piores) | H1 (risco no modelo pequeno), augmentation | [F] |
| 091 | O'Shaughnessy, IEEE THMS 2024 | Revisão de realce | — | "Usar fala realçada como pré-processador de ASR frequentemente degrada a acurácia" | Central, baselines | [F] |
| 036 | Gour et al., CSSP 2023 | 7 métodos clássicos de realce | NOIZEUS (babble 0/5/10/15 dB), SVD | Wiener e métodos geométricos (m5–m7) melhores; sem ASR | Baselines clássicos | [F] |
| 059 | Maheshwari et al., ICASSP 2025 | Benchmark de ASR conversacional | TalkBank (CallFriend/CallHome) | Queda grande de WER vs benchmarks de leitura | Limitações de avaliação | [F] (abstract e introdução) |
| 068 | Zhong, Wu, He, EIT 2025 | Avaliação multidimensional de ASR (Conformer, Whisper, DeepSpeech2) | AISHELL-1, THCHS-30, corpus próprio; ruído branco e de rua −5/0/5 dB | Whisper-large: 8,2 % na leitura; a 0 dB, 22,5 % vs Conformer 19,8 % | Limitações, robustez | [F] |

---------------------------------------------------------------------
## 2. Fichas detalhadas

### 054 — Wang, Zhao & Qian (SJTU)
- **Referência (ABNT):** WANG, W.; ZHAO, S.; QIAN, Y. Advancing non-intrusive suppression on enhancement distortion for noise robust ASR. In: IEEE INTERNATIONAL CONFERENCE ON ACOUSTICS, SPEECH AND SIGNAL PROCESSING (ICASSP), 2025. DOI: 10.1109/ICASSP49660.2025.10889088. Páginas: não consta (artigo de 5 páginas).
- **Problema/dados:** realce (SE) em cascata com ASR piora o ASR por artefatos. Inglês: treino simulado com fala limpa do CHiME-4 (tr_05_simu_1_ch) e ruído do DNS, SNR −5 a 20 dB com reverberação (RT60 300–800 ms); módulo DS treinado no tr_05_real_1_ch; avaliação nos conjuntos reais 1 canal dev/eval. Mandarim: AISHELL-1 + DNS para o SE; conjunto próprio de comandos de voz (cozinha e shopping), 30 min para treinar o DS, 2 h de dev e 2 h de teste.
- **Método:** DS opera nas bandas T-F dos espectrogramas complexos original e realçado e mistura as duas com um coeficiente por banda e quadro (S∈[0,1]); SE e ASR ficam congelados. Backbone BSRNN; variante DS4BSRNN. Treino só do DS com a perda do ASR. SE: janela 512, hop 128, 100 épocas, Adam, lr 1e-3, weight decay 1e-5. DS: 4.000 atualizações, Adam, lr 0,01, L=1, LSTM com 16 unidades. Baseline OA ("observation adding"): X̂ = S_OA·X + (1−S_OA)·X̃, S_OA ajustado no dev.
- **Resultados (Tabela III, WER %, CHiME-4 real, Whisper sem FT no CHiME-4, dev / eval):**

| Método | tiny dev | tiny eval | medium dev | medium eval | large dev | large eval |
|---|---|---|---|---|---|---|
| Ruidoso | 21,76 | 35,03 | 5,55 | 8,63 | 4,41 | 6,69 |
| BSRNN (realce) | 25,71 | 40,91 | 8,31 | 16,90 | 7,33 | 13,46 |
| + OA | 16,50 | 26,24 | 5,19 | 8,17 | 4,25 | 6,36 |
| + DS | 14,92 | 24,15 | 4,93 | 7,53 | 4,01 | 5,84 |
| + DS4BSRNN | 15,31 | 23,72 | 4,83 | 7,72 | 3,89 | 5,69 |

  Mandarim (Tabela I, CER): o realce de 1 canal piora vários conjuntos (ex.: cozinha dev, Inter-SubNet 1ch: 11,59 → 19,24); OA e DS recuperam.
- **Limitações declaradas:** [L] o texto lido não traz seção de limitações. Citações do próprio texto: métodos anteriores exigem retreino do SE/ASR, e o fator OA precisa de ajuste conforme o SNR.
- **Uso no projeto:** (a) respalda a conclusão central (D9): realce piora o Whisper nos três tamanhos (tiny eval 35,03 → 40,91; medium 8,63 → 16,90; large 6,69 → 13,46), e o tiny já é o mais sensível ao ruído (35,03 vs 8,63 no medium). (b) Mistura `λ·realçado + (1−λ)·original` antes do Whisper é o baseline OA: barato e sem treino [P: implementar como `--realce mistura`]. (c) Sustenta H1 indiretamente (o ganho vem de adaptar à condição real). O DS foi treinado com dados reais ruidosos, então não é um controle limpo.
- **Aproveitável em CPU com tiny:** a mistura OA (sem treino). O DS exige treino com o ASR e fica fora do orçamento [H].
- **Confiança:** [F].

### 085 — Liu & Qu (PEFT do Whisper)
- **Referência:** LIU, Y.; QU, D. Parameter-efficient fine-tuning of Whisper for low-resource speech recognition. In: INTERNATIONAL SEMINAR ON ARTIFICIAL INTELLIGENCE, NETWORKING AND INFORMATION TECHNOLOGY (AINIT), 5., 2024. p. 1522-1525 (início 1522 confirmado; fim a conferir). DOI: 10.1109/AINIT61980.2024.10581773.
- **Problema/dados:** Fleurs, 7 idiomas (Af, Be, Is, Kk, Mr, Ne, Sw), ~12 h por idioma, treino <10 h, falantes de treino distintos de dev/teste. Sem ruído, sem pt-BR.
- **Método:** modelo Whisper Large-v2 (1,55 B; referido como PT). FT completo: AdamW, 35 épocas, warmup de 10 % até lr 1e-5 e decaimento linear, batch 8, GPU A40 48 GB, melhor checkpoint por WER. Adapter (BA): lr 3e-4, d=64 (testou 32, 64, 128, 256), ~0,8 % dos parâmetros, tempo de FT >5× menor. **LoRA: em Q e V da atenção de todas as camadas do encoder e do decoder, r=32, α=64, batch 4, GPU A100 80 GB, demais hiperparâmetros iguais ao FT completo (logo lr 1e-5 pelo texto, [I] valor baixo para LoRA, conferir no PDF); 0,67 % dos parâmetros.**
- **Resultados (WER %, média dos 7 idiomas):** PT 40,39 · FT 17,39 (−56,94 % relativo) · BAFT 19,02 · LoRAFT 21,40 (−47,01 % relativo) · BAFT só nas 9 camadas de cima do encoder 18,65. Referência de tamanho (Tabela 1, zero-shot): tiny 109,53, base 96,10, small 68,93, medium 53,49, large 47,11.
- **Limitações declaradas:** PEFT fica um pouco abaixo do FT completo; escolha depende do caso e dos recursos. Trabalho futuro: adapters adicionais e dados multilíngues.
- **Uso:** M03 (receita de LoRA: Q,V; α=2r). Cuidado: o modelo é o Large-v2 em GPU, não o tiny em CPU. Não há ruído nem teste de esquecimento nesse artigo. A afirmação "PEFT resolve o esquecimento catastrófico" aparece só na introdução, como citação de outros trabalhos [F, mas não é resultado deles].
- **Aproveitável em CPU com tiny:** a escolha de módulos (Q e V) e a razão α=2r. O rank 32 e o lr são de outro porte de modelo.
- **Confiança:** [F].

### 100 — Rijal et al. (Whisper em nepalês)
- **Referência:** RIJAL, S.; ADHIKARI, S.; DAHAL, M.; AWALE, M.; OJHA, V. Whisper finetuning on Nepali language. In: INTERNATIONAL CONFERENCE ON ELECTRICAL, COMPUTER, COMMUNICATIONS AND MECHATRONICS ENGINEERING (ICECCME), 5., 2025, Zanzibar. DOI: 10.1109/ICECCME64568.2025.11277459. Páginas: não consta.
- **Problema/dados:** Fleurs 10,38 h, Common Voice 1,28 h, SLR43 2,82 h, SLR143 1,25 h e corpus próprio 13,58 h (após limpeza de 18,24 h). Total 33,97 h brutas. Augmentation: ruído branco de 8000 Hz via torchaudio, que dobra o corpus próprio (27,17 h; total 42,9 h). Divisão 80/20 por dataset. Hardware: i9-10900, 64 GB, RTX 3090.
- **Método:** FT completo (não é LoRA) de Whisper tiny, base, small e medium; lr, batch, otimizador e nº de passos: **não consta** (o texto diz "epochs" 1500 e 4000, que parecem passos [I]). Early stop em 1500.
- **Resultados (WER %):** Tabela IV, Whisper original → deles: Fleurs tiny 101,8 → 68,5; base 102,4 → 70,2; small 69,5 → 36,2; medium 54,4 → 23,8. all_combined tiny 173,3 → 71,4. Tabela III (1500 épocas), all_combined → augmentado: tiny 81,87 → 83,24 (pior), base 82,15 → 81,46, small 56,78 → 56,11, medium 47,32 → 44,30. Os autores dizem que o ganho do ruído branco é "modesto (~3 %)" e que ajudou a evitar overfitting.
- **Limitações declaradas:** augmentation "ingênua"; tiny/base geram saída em outra escrita (WER >100 %); large não foi treinado por limite de GPU.
- **Uso:** mostra que, no tiny, FT + ruído branco sozinho não garantiu ganho. Não há controle "FT só com dado limpo" no mesmo corpus, então **não testa H3** [L]. Reforça a necessidade de dev set com texto separado do treino.
- **Aproveitável em CPU com tiny:** a ideia de augmentation simples e o early stop; os hiperparâmetros não constam.
- **Confiança:** [F].

### 055 — Chien & Sun (APSIPA 2024)
- **Referência:** CHIEN, J.-T.; SUN, W.-Y. Adversarial augmentation and adaptation for speech recognition. In: ASIA PACIFIC SIGNAL AND INFORMATION PROCESSING ASSOCIATION ANNUAL SUMMIT AND CONFERENCE (APSIPA ASC), 2024. DOI: 10.1109/APSIPAASC63619.2025.10848962 (como impresso no rodapé). Páginas: não consta (6 páginas).
- **Problema/dados:** overfitting ao adaptar backbone grande com poucos dados. Common Voice turco (3.478 falas de treino, 1.647 de teste) e LibriSpeech 100 h (31.242 / 2.620).
- **Método:** wav2vec2.0 e HuBERT (315 M) congelados; dois adapters por bloco do encoder (24 blocos), gargalo 768→64→768 (o texto diz 768, a Tabela I diz hidden 1024: inconsistência do original), 3,1 M parâmetros treináveis. Augmentation adversarial (perturbação por gradiente, ε=1, α=0,1, 3 iterações internas, norma ℓ2), não é ruído acústico aditivo. Batch 32 (CV) e 4 (LibriSpeech), RTX 3090. **lr e épocas: não consta.** Não usa LoRA.
- **Resultados (WER %):** wav2vec2: CV baseline 35,5 → AAA 31,7; LibriSpeech 4,25 → 3,94. HuBERT: CV 51,3 → 47,8; LibriSpeech 8,86 → 4,77. Custo: treino ~2× mais longo no CV (55 min → 2 h 8 min).
- **Limitações declaradas:** trabalho futuro em outras aplicações; não há seção de limitações.
- **Uso:** apoia a ideia "backbone congelado + poucos parâmetros + augmentation" (M03). **Não é evidência de ruído realista** (a perturbação é adversarial): citar assim para não superestimar.
- **Aproveitável em CPU com tiny:** só o princípio (congelar o backbone). A augmentation adversarial dobra o tempo de treino e é descartada.
- **Confiança:** [F].

### 080 — Kwok, Yip & Chng (regularização em dois estágios)
- **Referência:** KWOK, C. Y.; YIP, J. Q.; CHNG, E. S. Low resource language adaptation using two-stage regularization for multilingual ASR. In: INTERNATIONAL CONFERENCE ON ASIAN LANGUAGE PROCESSING (IALP), 2024. p. 332-. DOI: 10.1109/IALP63756.2024.10661108. Página final: não consta.
- **Problema/dados:** adaptar o Whisper a idiomas pouco vistos sem esquecer os usados. Common Voice: galego e hindi (alvo), inglês e alemão (esquecimento); 10 h de treino, 1 h de validação e 1 h de teste por idioma.
- **Método:** Whisper small e large-v2, parâmetros completos (não é LoRA). Estágio 1: MAS (regularização forte), 2 épocas, lr inicial 8e-5; estágio 2: ER (replay de 1 h), 1 época, lr 1e-5. AdamW, batch 4, ReduceLROnPlateau, ~meio dia numa A40.
- **Resultados (small, WER %):** zero-shot gl 33,21, hi 82,02, en 14,57, de 14,00. FT sem regularização: gl 14,06, hi 22,70, mas **alemão 14,00 → >100 %** (perda total). MAS-ER: média 16,09 → 15,46 (ciente do idioma) e 18,59 → 15,52 (agnóstico).
- **Limitações declaradas:** no large-v2 a variante MAS/ER é pequena demais para adaptar (conclusão do texto, [I] resumida).
- **Uso:** **H2**: prova que FT completo apaga capacidade fora do domínio; sugere incluir **replay de dado limpo** (ER) ou LoRA com lr moderado e medir o limpo antes e depois. Liga-se ao M04.
- **Aproveitável em CPU com tiny:** o replay (barato) e a avaliação antes/depois. A regularização MAS não foi avaliada para custo.
- **Confiança:** [F].

### 066 — Niu, Qu, Chen & Hu (Mixer)
- **Referência:** NIU, T.; QU, D.; CHEN, Y.; HU, H. Enhancing large-scale pre-trained models with Mixer for far-field ASR. In: INTERNATIONAL CONFERENCE ON ARTIFICIAL INTELLIGENCE AND COMPUTER ENGINEERING (ICAICE), 5., 2024. p. 972-976 (início 972 confirmado; 5 páginas). DOI: 10.1109/ICAICE63571.2024.10864289.
- **Problema/dados:** ASR de campo distante (baixo SNR, reverberação). DiPCo (jantar com múltiplos falantes), pré-processado com WPE e beamforming; falas de 3 a 30 s; dev para adaptar, test para testar. Horas: **não consta**.
- **Método:** Whisper small (244 M), medium, large-v2, large-v3. **LoRA r=4** (0,4977 M parâmetros no small, 2,21 M no large); **alpha e módulos-alvo: não consta**; lr 1e-3, batch 8, 5 épocas, Adam. Mixer: interpolação de features em uma camada k (k=0 = log-mel) e da perda, Beta com α=0,5, τ=15 % dos lotes.
- **Resultados (Tabela I, WER %; small / medium / large-v2 / large-v3 / média):** zero-shot 46,98 / 42,76 / 46,11 / 42,04 / 44,47 · FT completo 59,07 / 49,36 / – / – · LoRA 52,65 / 39,70 / 42,24 / 37,41 / 43,00 · +SpecAugment 62,94 / 39,14 / 40,56 / 41,84 / 46,12 · +Mixer 49,15 / 38,46 / 38,50 / 36,07 / 40,55. O abstract fala em "−3,6 % de WER"; a conta direta com a tabela não bate de forma simples, [I] conferir o que o 3,6 mede.
- **Limitações declaradas:** [L] não encontrei seção de limitações no trecho lido. Texto: FT completo causou overfitting por diferença de distribuição; large não foi ajustado por completo.
- **Uso:** **alerta para H1 no tiny**: no small, LoRA piorou o WER em relação ao zero-shot (46,98 → 52,65) e o Mixer só recuperou parcialmente. Modelos menores têm menos folga; manter o conjunto limpo no controle. Mixer é opcional [P]. Apoia a escolha de ruído de treino (P4) só de forma indireta.
- **Aproveitável em CPU com tiny:** lr 1e-3, batch 8 e r pequeno como ponto de partida; o Mixer é opcional.
- **Confiança:** [F].

### 091 — O'Shaughnessy (revisão)
- **Referência:** O'SHAUGHNESSY, D. Speech enhancement: a review of modern methods. **IEEE Transactions on Human-Machine Systems**, v. 54, n. 1, p. 110-[última não consta; o texto lido chega à p. 120 no mínimo], jan. 2024.
- **Conteúdo:** de subtração espectral e Wiener a DNNs; métricas (MMSE, STOI, PESQ, SNR segmental); bases de dados.
- **Afirmações úteis (texto próprio):** "usar fala realçada como pré-processador de ASR frequentemente degrada a acurácia"; PESQ e STOI têm limitações; demonstrações comerciais usam SNR positivo e mostram supressão de distorção sem ganho de inteligibilidade; muitos métodos são sensíveis a descompasso treino-teste. Sem números de WER, e a primeira afirmação aparece sem citação direta.
- **Uso:** base teórica da conclusão central ("melhorar SNR/STOI não reduz o WER") e da seção de baselines (relatório). Confiança [F] para as frases; [I] para qualquer extrapolação.

### 036 — Gour et al.
- **Referência:** GOUR, G. B.; UDAYASHANKARA, V.; BADAKH, D. K.; KULKARNI, Y. A. Quest for speech enhancement method in the analysis of pathological voices. **Circuits, Systems, and Signal Processing**, v. 42, p. 3617-3648, 2023. DOI: 10.1007/s00034-022-02286-y.
- **Problema/dados:** 7 métodos clássicos (m1 = subtração espectral multibanda, m2 = Kalman, m3–m7 incluem Wiener TSNR/HRNR e métodos geométricos). NOIZEUS com ruído babble a 0, 5, 10 e 15 dB (30 amostras por SNR; 8 kHz), Saarbruecken (patologia) e dados de hospital.
- **Resultado:** Wiener e métodos geométricos (m5–m7) com melhor desempenho objetivo e menor tempo; Wiener com menor ruído residual; em 0–5 dB, Wiener melhor. Métricas objetivas (SNR segmental etc.), **sem ASR e sem WER**.
- **Limitações:** m7 deixa ruído residual; fase importa; trabalho futuro com DNN.
- **Uso:** justifica Wiener como baseline clássico e babble como segundo tipo de ruído (H6) [P]. Confiança [F].

### 059 — Maheshwari et al.
- **Referência:** MAHESHWARI, G.; IVANOV, D.; JOHANNET, T.; EL HADDAD, K. ASR benchmarking: need for a more representative conversational dataset. In: IEEE INTERNATIONAL CONFERENCE ON ACOUSTICS, SPEECH AND SIGNAL PROCESSING (ICASSP), 2025. DOI: 10.1109/ICASSP49660.2025.10888906. Páginas: não consta.
- **Conteúdo:** benchmark multilíngue de conversas telefônicas (TalkBank: CallFriend e CallHome) com filtragem automática de transcrições ruins. Queda grande de WER frente a LibriSpeech e Fleurs; correlação entre WER e disfluências. Exemplo citado: Canary 19 % no LibriSpeech vs 54 % no TalkBank (valor como impresso; 19 % para LibriSpeech parece estranho, [I] conferir no PDF).
- **Limitações declaradas:** não lidas (só abstract e introdução). **Uso:** limitação do LapsBM e do CETUC (fala lida; R4): resultados não se estendem a fala espontânea. Confiança [F] parcial.

### 068 — Zhong, Wu & He (EVAL-ASR)
- **Referência:** ZHONG, H.; WU, C.; HE, Y. EVAL-ASR: a multi-dimensional evaluation framework for the performance of Chinese speech recognition models. In: INTERNATIONAL CONFERENCE ON ELECTRONIC INFORMATION TECHNOLOGY (EIT), 4., 2025. DOI: 10.1109/EIT67313.2025.11231828. Páginas: não consta.
- **Dados/método:** AISHELL-1 (178 h), THCHS-30 (30 h) e corpus próprio; ruído branco e de rua a −5, 0 e 5 dB (SNR de −5 a 10 dB na descrição do conjunto); sotaque; velocidade; RTF e latência. Modelos: Conformer, Whisper-large (versão não especificada), DeepSpeech2.
- **Resultados:** WER Whisper 8,2 % (AISHELL-1), 12,1 % (THCHS-30), 17,8 % (corpus próprio); Conformer 8,7 / 13,6 %; DeepSpeech2 12,5 / 18,3 / 25,7 %. A 0 dB, Whisper 22,5 % vs Conformer 19,8 %.
- **Limitações:** foco em chinês; sem fine-tuning.
- **Uso:** justifica reportar WER em ruído e RTF/tempo, e não só WER limpo (R4). Confiança [F].

### Reservas
- **099 VoiceX** (BOUCHELLIGUA, W. **Arabian Journal for Science and Engineering**, v. 51, p. 11893-11920, 2026. DOI: 10.1007/s13369-025-10859-7): ASR E2E de poucos recursos com transfer learning; abstract fala em robustez (música); números, hiperparâmetros e dados: **não consta** nas notas desta sessão [apenas nota secundária].
- **037 Riya et al.** (RIYA; GUPTA, B.; LAMBA, S. S. An efficient anisotropic diffusion model for image denoising with edge preservation. **Computers & Mathematics with Applications**, 2021): variante do coeficiente de difusão do Perona-Malik em imagem; só serve ao baseline de EDP; detalhes **não consta**.

### Não lido (Fase 1 do prompt)
- **089** (Speaker-adaptive mixture of weight-decomposed LoRA experts, ASR on-device): **não lido**; só a nota da curadoria (variante DoRA do LoRA). Pendência da Fase 1.

---------------------------------------------------------------------
## 3. Parâmetros de partida para o LoRA (M03)

| Item | 085 (Whisper Large-v2) | 100 (tiny–medium) | 055 (wav2vec2/HuBERT) | 080 (small/large-v2) | 066 (small–large-v3), extra |
|---|---|---|---|---|---|
| Técnica | LoRA e adapter | FT completo | Adapter (gargalo 64) + augmentation adversarial | FT completo + regularização (MAS→ER) | LoRA + Mixer |
| rank | 32 | n/a | n/a (adapter d=64) | n/a | 4 |
| alpha | 64 | n/a | n/a | n/a | não consta |
| módulos-alvo | Q e V (atenção, encoder e decoder) | n/a | 2 adapters por bloco (atenção e feedforward) | todos os parâmetros | não consta |
| lr | 1e-5 pelo texto (LoRA); adapter 3e-4 | não consta | não consta | 8e-5 (est. 1) e 1e-5 (est. 2) | 1e-3 |
| passos/épocas | 35 épocas | "1500/4000 épocas" (ambíguo) | não consta | 2 + 1 épocas | 5 épocas |
| batch | 4 (LoRA); 8 (FT) | não consta | 32 (CV) e 4 (LibriSpeech) | 4 | 8 |
| dados | <10 h por idioma | 33,97 h brutas; 42,9 h c/ aug. | CV 3.478 falas; LS 100 h | 10 h por idioma | DiPCo dev (horas n/c) |
| parâmetros treináveis | 0,67 % | 100 % | 3,1 M de 315 M | 100 % | 0,50 M (small) a 2,21 M |
| WER antes → depois | 40,39 → 21,40 (FT: 17,39) | tiny 101,8 → 68,5 | CV 35,5 → 31,7 | gl 33,21 → 14,06 (FT livre) | small 46,98 → 52,65 (LoRA) |

**Faixa recomendada para Whisper tiny em CPU [P] (nenhum destes valores foi testado):** ver a tabela com proveniência na seção 9. Estimativa de parâmetros treináveis com r=8 (arquitetura do tiny, que **não** está nos PDFs: d=384, 4 camadas no encoder e 4 no decoder): ~0,15 M, cerca de 0,4 % do modelo [I]. Conferir com `print_trainable_parameters()`.

---------------------------------------------------------------------
## 4. Síntese por tema

**(a) Realce em cascata vs ASR.** 054 [F] mostra, com Whisper tiny, medium e large no CHiME-4 real, que o realce piora o WER em todos os tamanhos (tiny eval 35,03 → 40,91) e que misturar o sinal original ao realçado ou treinar um módulo de supressão de distorção recupera e supera o ruidoso (26,24 e 24,15). 091 [F] afirma que usar fala realçada como pré-processador de ASR frequentemente degrada a acurácia. 036 [F] só mede métricas de qualidade, sem ASR. Isso é coerente com a conclusão do projeto (SNR/STOI melhores sem WER menor), mas 054 usou o SE treinado e adaptou o DS com dado real, então não é idêntico ao desenho do projeto.

**(b) PEFT no Whisper com poucos dados.** 085 [F]: no Large-v2 com <10 h por idioma, LoRA (r=32, α=64, Q e V) reduz o WER médio de 40,39 para 21,40, perto do FT completo (17,39) com 0,67 % dos parâmetros. 066 [F]: no small, LoRA r=4 e lr 1e-3 piorou o WER sobre o zero-shot (46,98 → 52,65) em campo distante; em modelos maiores ajudou. 080 [F]: FT completo destruiu o alemão (14,00 → >100 %). Para o tiny em CPU não há evidência direta nos PDFs [L].

**(c) Augmentation com ruído.** 100 [F]: ruído branco simples deu ganho modesto (~3 % segundo os autores), nulo ou negativo no tiny (81,87 → 83,24). 066 [F]: Mixer melhorou o LoRA em todos os tamanhos, mas no small ficou acima do zero-shot; SpecAugment teve efeito pequeno ou negativo. 055 [F]: perturbação adversarial com adapter reduziu o WER, mas não é ruído acústico. Nenhum artigo tem um controle FT só limpo com o mesmo dado, então H3 [L] precisa de experimento próprio.

**(d) Baselines clássicos.** 036 [F]: Wiener (TSNR/HRNR) e métodos geométricos lideram entre 7 clássicos em NOIZEUS com babble de 0 a 15 dB, com menor ruído residual. 091 [F]: revisão de subtração espectral e Wiener até DNN. Sustenta Wiener como baseline e babble como segundo ruído (H6) [P].

**(e) Limitações de avaliação.** 059 [F]: benchmarks de leitura (LibriSpeech, Fleurs) superestimam o desempenho em conversa real (exemplo: 19 % → 54 %). 068 [F]: Whisper ganha em WER na leitura, mas perde robustez a 0 dB para o Conformer (22,5 vs 19,8 %); sugere reportar robustez e tempo. 091 [F]: PESQ e STOI têm limitações. Para o projeto: LapsBM e CETUC são fala lida, então declarar a limitação.

---------------------------------------------------------------------
## 5. Referências (ABNT)

**Completas (exceto onde marcado):**

- CHIEN, J.-T.; SUN, W.-Y. Adversarial augmentation and adaptation for speech recognition. In: ASIA PACIFIC SIGNAL AND INFORMATION PROCESSING ASSOCIATION ANNUAL SUMMIT AND CONFERENCE (APSIPA ASC), 2024. DOI: 10.1109/APSIPAASC63619.2025.10848962. **[páginas: não consta]**
- GOUR, G. B.; UDAYASHANKARA, V.; BADAKH, D. K.; KULKARNI, Y. A. Quest for speech enhancement method in the analysis of pathological voices. **Circuits, Systems, and Signal Processing**, v. 42, p. 3617-3648, 2023. DOI: 10.1007/s00034-022-02286-y.
- KWOK, C. Y.; YIP, J. Q.; CHNG, E. S. Low resource language adaptation using two-stage regularization for multilingual ASR. In: INTERNATIONAL CONFERENCE ON ASIAN LANGUAGE PROCESSING (IALP), 2024. p. 332-. DOI: 10.1109/IALP63756.2024.10661108. **[página final: não consta]**
- LIU, Y.; QU, D. Parameter-efficient fine-tuning of Whisper for low-resource speech recognition. In: INTERNATIONAL SEMINAR ON ARTIFICIAL INTELLIGENCE, NETWORKING AND INFORMATION TECHNOLOGY (AINIT), 5., 2024. p. 1522-1525. DOI: 10.1109/AINIT61980.2024.10581773. **[página final a conferir]**
- MAHESHWARI, G.; IVANOV, D.; JOHANNET, T.; EL HADDAD, K. ASR benchmarking: need for a more representative conversational dataset. In: IEEE INTERNATIONAL CONFERENCE ON ACOUSTICS, SPEECH AND SIGNAL PROCESSING (ICASSP), 2025. DOI: 10.1109/ICASSP49660.2025.10888906. **[páginas: não consta]**
- NIU, T.; QU, D.; CHEN, Y.; HU, H. Enhancing large-scale pre-trained models with Mixer for far-field ASR. In: INTERNATIONAL CONFERENCE ON ARTIFICIAL INTELLIGENCE AND COMPUTER ENGINEERING (ICAICE), 5., 2024. p. 972-976. DOI: 10.1109/ICAICE63571.2024.10864289.
- O'SHAUGHNESSY, D. Speech enhancement: a review of modern methods. **IEEE Transactions on Human-Machine Systems**, v. 54, n. 1, p. 110-**[final não consta]**, jan. 2024.
- RIJAL, S.; ADHIKARI, S.; DAHAL, M.; AWALE, M.; OJHA, V. Whisper finetuning on Nepali language. In: INTERNATIONAL CONFERENCE ON ELECTRICAL, COMPUTER, COMMUNICATIONS AND MECHATRONICS ENGINEERING (ICECCME), 5., 2025, Zanzibar. DOI: 10.1109/ICECCME64568.2025.11277459. **[páginas: não consta]**
- WANG, W.; ZHAO, S.; QIAN, Y. Advancing non-intrusive suppression on enhancement distortion for noise robust ASR. In: IEEE INTERNATIONAL CONFERENCE ON ACOUSTICS, SPEECH AND SIGNAL PROCESSING (ICASSP), 2025. DOI: 10.1109/ICASSP49660.2025.10889088. **[páginas: não consta]**
- ZHONG, H.; WU, C.; HE, Y. EVAL-ASR: a multi-dimensional evaluation framework for the performance of Chinese speech recognition models. In: INTERNATIONAL CONFERENCE ON ELECTRONIC INFORMATION TECHNOLOGY (EIT), 4., 2025. DOI: 10.1109/EIT67313.2025.11231828. **[páginas: não consta]**

**Reservas (não lidas):**

- BOUCHELLIGUA, W. VoiceX: an end-to-end speech recognition model for low-resource languages using transfer learning. **Arabian Journal for Science and Engineering**, v. 51, p. 11893-11920, 2026. DOI: 10.1007/s13369-025-10859-7.
- RIYA; GUPTA, B.; LAMBA, S. S. An efficient anisotropic diffusion model for image denoising with edge preservation. **Computers & Mathematics with Applications**, 2021.

**Pendentes (da curadoria, ainda sem dados dos PDFs):** 089 (SAMD LoRA/DoRA), 052, 064, 047, 005, Eger et al., Nespoli et al.

---------------------------------------------------------------------
## 6. Atualização do contexto mestre

Os blocos das seções 9, 10, 11, 13 e 16 já foram incorporados ao `CONTEXTO_MESTRE.md` v1.3 (26/11/2026). Não é necessário colá-los de novo. A síntese por tema está na seção 4 deste arquivo.

---------------------------------------------------------------------
## 7. Campos "não consta" e PDFs a reabrir

| PDF | Campo | Onde procurar |
|---|---|---|
| 054 | páginas da publicação; seção de limitações | PDF (OCR sem numeração de páginas) |
| 085 | página final; lr efetivo do LoRA; nº de épocas do LoRA | PDF, seção III.C e Tabela 3 |
| 100 | lr, batch, otimizador, passos; significado de "epochs" 1500/4000; páginas | PDF, seções III–IV |
| 055 | lr, épocas, páginas; inconsistência 768 vs 1024 do adapter | PDF, seção IV |
| 080 | página final; resultados no large-v2 | PDF, Tabela II |
| 066 | alpha e módulos-alvo do LoRA; horas do DiPCo; limitações; o que mede o "−3,6 %" | PDF, seção III.B e Tabela I |
| 091 | página final | PDF (cabeçalho das últimas páginas) |
| 059 | páginas; checar o 19 % no LibriSpeech; limitações | PDF |
| 068 | páginas; versão do Whisper-large; limitações | PDF |
| 036 | limitações explícitas (só lida a conclusão) | PDF |
| 099, 037 | tudo, exceto referência | PDF |
| **089** | **a ficha inteira (Fase 1 do prompt)** | **PDF a anexar** |
| todos | página de origem de cada número (critério de aceitação do prompt) | PDFs abertos |
| 097, 063 | decisão do usuário: anexar os PDFs ou manter fora | — |

Dropout, otimizador e precisão do LoRA: não constam nos artigos lidos (ver proveniência na seção 9).

---------------------------------------------------------------------
## 8. Matriz de decisão

Custo = custo em CPU no orçamento de ~6 h, qualitativo [I].

| Técnica | Artigo | Aplicabilidade | Custo (CPU) [I] | Decisão | Justificativa | Módulo |
|---|---|---|---|---|---|---|
| LoRA no Whisper tiny + ruído | 085, 055, 100, 080, 066 | Alta, mas nenhum artigo usa tiny em CPU [L] | Médio; só medido no M03 | **Implementar**, condicionado ao teste de 20 passos | 085: 40,39 → 21,40 no Large-v2; 066: pode piorar o small | M03–M04 |
| Controle FT só limpo vs com ruído | (próprio) | Alta; nenhum PDF traz o controle [L] | Dobra o custo do treino | **Implementar** se o custo permitir | Sem ele, ganho pode ser só adaptação de domínio (H3) | M04 |
| Replay de dado limpo no lote | 080 | Alta | Baixo | **Adaptar** [P] | FT completo apagou capacidade fora do domínio (alemão 14,00 → >100 %) | M04 |
| Mistura λ·realçado+(1−λ)·original | 054 (baseline OA) | Média | Muito baixo, sem treino | **Experimentar** só com tempo | 054: OA recupera e supera o ruidoso (26,24 vs 35,03) | — |
| Módulo DS treinável | 054 | Baixa | Alto (treino com o ASR) | **Descartar** nesta execução | Fora do orçamento [H] | — |
| Adapter de gargalo | 085, 055 | Média | Médio | **Experimentar** só se o LoRA falhar | 085: 19,02 vs 21,40 | — |
| Augmentation: SNRs e tipos de ruído (branco, rosa, babble) | 100, 066 | Alta | Baixo | **Adaptar** | Ganho modesto ou nulo no tiny (100); ruído de treino ratificado em P4 | M03 |
| Mixer | 066 | Média | Médio | **Experimentar** só se sobrar tempo | Ajudou modelos maiores, não o small | — |
| Augmentation adversarial | 055 | Baixa | Alto (~2× o tempo de treino no 055) | **Descartar** | Custo e escopo; não é ruído acústico | — |
| Wiener como baseline | 036, 091 | Alta | Muito baixo | **Manter** (já implementado) | Wiener e geométricos lideram entre os clássicos em babble de 0–15 dB | — |
| Wiener α adaptativo ao SNR | 039 (não lido) | Média [I] | Baixo | **Experimentar** (baixa prioridade) | Só nota secundária | — |
| Subtração espectral não linear | 046, 008 (não lidos) | Média [I] | Baixo | **Experimentar** (baixa prioridade) | Só nota secundária | — |
| Coeficientes novos do Perona-Malik | 009, 023, 037 (não lidos) | Baixa [I] | Baixo | **Experimentar** (baixa prioridade) | Só nota secundária | — |
| DoRA / mistura de especialistas | 089 (não lido) | Desconhecida [L] | Médio | **Descartar** nesta execução | Prazo; **ler o 089 antes de fechar** (Fase 1 do prompt) | — |
| Augmentation com TTS | 064, 101 (não lidos) | Baixa | Alto | **Descartar** | Exige TTS | — |
| Difusão generativa (RDSE) | 005 (não lido) | Baixa | Alto (GPU) | **Descartar** | Outro sentido de "difusão" | — |
| Realce com atenção, complexo ou duas etapas | 001, 038, 047, 027, 012 (não lidos) | Baixa | Alto | **Descartar agora** | Trabalho futuro | — |
| NASS-VAE | 083 (não lido) | Baixa | Alto | **Descartar agora** | Futuro, com gravações reais | — |
| Realce seletivo por SNR, desacoplamento | 063, 097 | — | — | **Fora da seleção vigente** | Removidos pelo usuário; 097 só como trabalho futuro | — |

Divergências em relação à seção 10 do contexto mestre: nenhuma. Foram acrescentadas as linhas de Wiener como baseline e de Mixer, e a coluna de custo.

---------------------------------------------------------------------
## 9. Hiperparâmetros iniciais do LoRA (M03) com proveniência

"Extraído" = lido no PDF (OCR). "Prática comum" = não consta nos artigos lidos. "Proposta" = escolha própria, a validar no M03. Nenhum valor foi testado.

| Parâmetro | Valor de partida [P] | Proveniência | Fonte e observação |
|---|---|---|---|
| rank r | 8 (faixa 8 a 16) | **Proposta** | Extraído: r=32 em 085 (Large-v2) e r=4 em 066 (small). O 8 é intermediário, escolhido por o tiny ser menor |
| alpha | 16 (2×r) | **Extraído** (razão) | 085: r=32, α=64. 066: alpha não consta [L] |
| módulos-alvo | q_proj e v_proj, encoder e decoder | **Extraído** | 085. 066: não consta [L] |
| dropout do LoRA | 0,05 | **Prática comum** | Não consta nos artigos lidos |
| lr | varrer {1e-4, 5e-4, 1e-3} | **Extraído** (1e-3) + **Proposta** (varredura) | 066: 1e-3. 085: texto diz "iguais ao FT completo", ou seja 1e-5 [I]; valor baixo para LoRA, conferir no PDF [L] |
| batch | 8 (acumular gradiente se faltar memória) | **Extraído** | 066: 8; 085: 4 (LoRA) |
| otimizador | AdamW | **Extraído** (parcial) | 085 e 080: AdamW; 066: Adam |
| precisão | fp32 | **Proposta** | Não consta nos artigos; coerente com P3 (harness em fp32 na CPU) |
| épocas | 2 a 5 como referência | **Extraído** | 066: 5; 080: 2 + 1. 085: 35 épocas, em modelo muito maior |
| passos | (6 h × 3600 s) ÷ (s por passo medido) | **Proposta** | Definir só após a medição de 20 passos (R7) |
| dado limpo no lote | 20 a 30 % | **Proposta** | 080 e 066 mostram piora fora do domínio, mas a porcentagem não vem dos artigos |
| ruído no treino | branco, rosa, babble; SNR uniforme em [−5, 20] dB | **Proposta** (P4, D12 ratificadas) | 100 usou só ruído branco; 066 não usou ruído aditivo |
| dados de treino | `lora_train`: 2,99 h, 266 frases | **Medido** (M01) | 085 usou <10 h por idioma; 080, 10 h |
| parâmetros treináveis | ~0,15 M (~0,4 %) com r=8 | **Inferência** | 085: 0,67 % com r=32. Conferir com `print_trainable_parameters()` |

Nota sobre dados: `lora_train` (2,99 h) fica abaixo da faixa dos artigos (≈10 h), o que é o risco R9 do contexto mestre.
