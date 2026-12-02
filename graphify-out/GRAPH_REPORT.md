# Graph Report - audio_lab  (2026-12-01)

## Corpus Check
- 80 files · ~56,461 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 36 file(s) not represented in the graph (top: .csv 33, (none) 1, .ipynb 1)
- WARNING: 36 of 116 files seen (31%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 595 nodes · 1135 edges · 44 communities (39 shown, 5 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 87 edges (avg confidence: 0.85)
- Token cost: 473,513 input · 0 output

## Community Hubs (Navigation)
- Treino U-Net e registro MLflow
- Benchmark ASR (benchmark_asr.py)
- Análise de dados e áudios do glossário
- Exploração dos datasets FalaBrasil
- Protocolo experimental e ruído
- Figuras de espectrogramas e fluxo
- Geração do relatório .docx
- Figuras dev_lambda e test_v2
- Núcleo do edp_lab
- Figuras didáticas das EDPs
- Contexto e canvas do projeto
- Slides: hipóteses e dados
- Wiener e máscaras de ruído
- Bibliografia lida (Whisper/LoRA)
- Figuras de dados e ruídos
- Mistura OA e U-Net
- Splits e Whisper small
- Hipóteses H1-H3 do relatório
- Correção do DC e dependências
- Painéis: EDP, mistura, Wiener
- LoRA (planejado, não feito)
- EDPs Perona-Malik e Wiener
- Resultados obsoletos tiny/small
- Métricas SNR, LSD, STOI
- Apresentação HTML (slides)
- Problema e trabalhos futuros
- Reprodução e run_lab
- Lição: STOI vs WER
- D9: sinal não prevê WER
- Requisitos e relatório antigo
- Equação do calor e Perona-Malik
- STFT, dB e fase
- Geração da apresentação
- README e documentos-chave
- Estado atual e modelo U-Net
- Esquecimento catastrófico
- Perfil espectral
- Matriz bibliográfica
- Fala lida e avaliação ASR
- Painel limpo e escala
- Áudio sintético de teste
- Painel U-Net
- Gour et al. (Wiener)
- Vigia do laps_test

## God Nodes (most connected - your core abstractions)
1. `README: Ouvir não é entender` - 25 edges
2. `CONTEXTO MESTRE v2.0` - 19 edges
3. `normalizar_texto()` - 15 edges
4. `misturar()` - 14 edges
5. `main()` - 14 edges
6. `aplicar_edp()` - 13 edges
7. `_salvar()` - 12 edges
8. `Fonte dos slides (fonte.html)` - 12 edges
9. `Bibliografia lida (054, 091, 036, 059, 068, 085, 066, 080, 100, 055, Taal)` - 12 edges
10. `rodar()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `Ouvir não é entender (conversão do .docx)` --semantically_similar_to--> `Ouvir não é entender (relatório final)`  [INFERRED] [semantically similar]
  graphify-out/converted/RELATORIO_FINAL_042f4d01.md → docs/RELATORIO_FINAL.md
- `Slide A virada: qualidade vs WER` --semantically_similar_to--> `Lição: SNR/STOI não medem o que o reconhecedor precisa`  [INFERRED] [semantically similar]
  apresentacao/fonte.html → README.md
- `Slide Por quê: a máscara apaga palavras (S/D/I)` --semantically_similar_to--> `Mecanismo: remoções de palavras pela máscara`  [INFERRED] [semantically similar]
  apresentacao/fonte.html → README.md
- `aplicar_frente()` --calls--> `realcar()`  [INFERRED]
  benchmark_asr.py → treino/modelo.py
- `main()` --calls--> `carregar()`  [INFERRED]
  benchmark_asr.py → treino/modelo.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Rotas de realce comparadas antes do Whisper** — docs_relatorio_final_pm_seletivo, docs_relatorio_final_wiener_filter, docs_relatorio_final_unet, docs_relatorio_final_observation_adding, docs_relatorio_final_whisper_small [EXTRACTED 1.00]
- **Divisão v2 sem vazamento de locutor e frase** — docs_protocolo_experimental_splits_v2, docs_protocolo_experimental_lora_train, docs_protocolo_experimental_lora_dev, docs_protocolo_experimental_laps_dev, docs_protocolo_experimental_laps_test [EXTRACTED 1.00]
- **Literatura que sustenta D9 (realce piora ASR)** — docs_bibliografia_e_matriz_d9, docs_bibliografia_e_matriz_paper_054_wang, docs_bibliografia_e_matriz_paper_091_oshaughnessy, docs_bibliografia_e_matriz_observation_adding [INFERRED 0.85]
- **Rotas de pré-processamento comparadas antes do Whisper** — readme_edp_difusao, readme_filtro_wiener, readme_u_net, readme_mistura_0_5, readme_whisper_small, docs_contexto_canvas_audio_lab_atualizado_baseline_sem_filtro [EXTRACTED 1.00]
- **Protocolo de dados: CETUC treina, LapsBM avalia (dev/test)** — readme_cetuc, readme_lapsbm, readme_laps_dev, readme_laps_test, readme_splits_v2 [EXTRACTED 1.00]
- **Resultados invalidados pela correção do DC** — docs_resultados_asr_small_3frentes_obsoleto_readme, docs_resultados_tinybase_08nov_readme, docs_resultados_asr_small_3frentes_obsoleto_readme_correcao_dc [INFERRED 0.85]
- **U-Net piora ASR, Mistura 0,5 recupera** — docs_figuras_por_fala_unet_more_worsen, docs_figuras_sdi_babble0_unet_deletions, docs_figuras_qualidade_vs_wer_signal_not_recognition, docs_figuras_sdi_babble0_mistura_restores, docs_figuras_qualidade_vs_wer_mistura_reduces_wer [INFERRED 0.85]
- **Babble 0 dB SNR spectrogram comparison of enhancement methods** — docs_figuras_espectrogramas_babble0_paineis_limpo, docs_figuras_espectrogramas_babble0_paineis_ruidoso, docs_figuras_espectrogramas_babble0_paineis_calor, docs_figuras_espectrogramas_babble0_paineis_mistura_0_5, docs_figuras_espectrogramas_babble0_paineis_pm_seletivo, docs_figuras_espectrogramas_babble0_paineis_unet, docs_figuras_espectrogramas_babble0_paineis_wiener_pm_sel, docs_figuras_espectrogramas_babble0_paineis_escala [INFERRED 0.95]
- **Comparação de realce (Wiener, Perona-Malik) sobre WER do Whisper** — docs_resultados_asr_small_3frentes_obsoleto_wer_small, docs_resultados_asr_small_3frentes_obsoleto_wer_tiny, docs_resultados_asr_small_3frentes_obsoleto_wer_small_filtro_wiener, docs_resultados_asr_small_3frentes_obsoleto_wer_small_perona_malik, docs_resultados_asr_small_3frentes_obsoleto_wer_small_wer [INFERRED 0.95]
- **Caracterização dos dados (DC, duração, ruídos)** — docs_resultados_dados_dc_por_locutor, docs_resultados_dados_hist_duracao, docs_resultados_dados_espectro_ruidos, docs_resultados_dados_espectrogramas_mistura [INFERRED 0.85]
- **test_v2 WER figures across noise types (branco/babble/marrom)** — docs_resultados_test_v2_wer_branco, docs_resultados_test_v2_wer_babble, docs_resultados_test_v2_wer_marrom [INFERRED 0.95]
- **Dev-set lambda selection WER figures** — docs_resultados_dev_lambda_wer_babble, docs_resultados_dev_lambda_wer_branco, dev_lambda_mixture_weight_sweep [INFERRED 0.95]

## Communities (44 total, 5 thin omitted)

### Community 0 - "Treino U-Net e registro MLflow"
Cohesion: 0.07
Nodes (26): AdamW + OneCycle, MLflow, Registro, aplicar_todos(), boot_ic(), lsd_db(), main(), metricas() (+18 more)

### Community 1 - "Benchmark ASR (benchmark_asr.py)"
Cohesion: 0.06
Nodes (26): aplicar_frente(), carregar_modelo(), contagem_ops(), dist_edicao(), escolher_falas(), grafico(), lambda_mistura(), main() (+18 more)

### Community 2 - "Análise de dados e áudios do glossário"
Cohesion: 0.06
Nodes (21): ler(), main(), pool_para(), main(), salvar(), gravar(), main(), pool_babble() (+13 more)

### Community 3 - "Exploração dos datasets FalaBrasil"
Cohesion: 0.11
Nodes (16): Exploração de tars FalaBrasil (LapsBM, coddef), falabrasil/coddef (Código de Defesa do Consumidor), LapsBM original em 22050 Hz (WAV PCM16), analisar(), eh_lixo(), extrair(), main(), gerar() (+8 more)

### Community 4 - "Protocolo experimental e ruído"
Cohesion: 0.10
Nodes (15): Bootstrap pareado, 2000 reamostras por fala, Protocolo experimental (M01), ruido_det.py (ruído determinístico), adicionar_ruido_tipo, Experimento A: qualidade do sinal, Experimento B: ASR (WER do faster-whisper), faster-whisper (Whisper small), LapsBM (FalaBrasil) (+7 more)

### Community 5 - "Figuras de espectrogramas e fluxo"
Cohesion: 0.10
Nodes (24): Espectrogramas babble 0 dB (LapsBM-F015), EDP (calor / Perona-Malik) em babble pioram WER acima de 100% (alucinação), Fala LapsBM-F015, babble SNR 0 dB: WER limpo 11%, sem filtro 44%, calor 111%, PM 122%, Wiener+PM 78%, U-Net 100%, Mistura 100%, Espectrogramas ruído branco 5 dB (LapsBM-F015), U-Net limpa visualmente o espectrograma mas piora WER (78%); mistura recupera transcrição correta, Fala LapsBM-F015, branco SNR 5 dB: WER sem filtro 33%, calor 56%, PM 33%, Wiener+PM 67%, U-Net 78%, Mistura 0,5 11%, Fluxo das rotas de processamento, Mistura 0,5 (0,5·U-Net + 0,5·y na forma de onda) (+16 more)

### Community 6 - "Geração do relatório .docx"
Cohesion: 0.17
Nodes (8): ajustar(), editar_documento(), esc(), modelo(), paginas_dos_titulos(), sumario(), texto(), titulos()

### Community 7 - "Figuras dev_lambda e test_v2"
Cohesion: 0.14
Nodes (20): Dev-set sweep of mixture weight lambda (mistura@0.3/0.5/0.7), dev_lambda WER babble (Whisper small, unet vs mistura@0.3/0.5/0.7), U-Net alone worsens WER in babble at 5/0 dB (~25%/~72% vs ~59% baseline), X-axis labeled 'ruido branco' despite babble filename (AMBIGUOUS labeling), dev_lambda WER branco (Whisper small, lambda sweep), Mixtures (lambda 0.3-0.7) slightly below baseline WER at 0 dB white (~37-38% vs ~40.6%); unet ~48.7%, test_v2 quality comparison grid (SNR/LSD/STOI x branco/babble/marrom), Brown noise: all enhancers lower STOI vs noisy input (ruidoso best ~0.97-1.0) (+12 more)

### Community 8 - "Núcleo do edp_lab"
Cohesion: 0.12
Nodes (6): adicionar_ruido(), adicionar_ruido_tipo(), carregar_audio(), gerar_ruido(), igualar_nivel(), listar_audios_pasta()

### Community 9 - "Figuras didáticas das EDPs"
Cohesion: 0.19
Nodes (9): fig_comparacao(), fig_consistencia(), fig_curvas(), fig_funcao_difusao(), fig_onda_e_espectrograma(), fig_resolucao_stft(), fig_variantes(), _salvar() (+1 more)

### Community 10 - "Contexto e canvas do projeto"
Cohesion: 0.15
Nodes (14): Slide espectrogramas babble 0 dB (LapsBM-F015), Canvas de IA: Audio Lab, Baseline: Whisper direto no áudio ruidoso, Proposta de valor: transcrição local, só CPU, privacidade, CONTEXTO MESTRE v2.0, BIBLIOGRAFIA_E_MATRIZ.md, Harness do M02 (em aberto), Ruído marrom quase não afeta o Whisper (+6 more)

### Community 11 - "Slides: hipóteses e dados"
Cohesion: 0.17
Nodes (13): Slide Hipóteses H1 EDP, H2 U-Net, H3 Mistura, Slide Por quê: a máscara apaga palavras (S/D/I), CETUC (treino da U-Net), EDPs de difusão (calor e Perona-Malik), FalaBrasil speech datasets (MIT), laps_dev (200 falas, 10 locutores), laps_test (500 falas, 25 locutores, aberto uma vez), LapsBM (avaliação com o Whisper) (+5 more)

### Community 12 - "Wiener e máscaras de ruído"
Cohesion: 0.14
Nodes (8): aplicar_edp(), de_db(), estimar_ruido(), fig_mascara(), ganho_reducao(), mascara_ruido(), mascara_vales(), variantes()

### Community 13 - "Bibliografia lida (Whisper/LoRA)"
Cohesion: 0.16
Nodes (14): Bibliografia lida (054, 091, 036, 059, 068, 085, 066, 080, 100, 055, Taal), Chien, Sun (APSIPA 2024) adapter e augmentation adversarial, Kwok, Yip, Chng (IALP 2024) esquecimento, Liu, Qu (AINIT 2024) LoRA no Whisper Large-v2, Maheshwari et al. (ICASSP 2025) fala lida superestima, Niu et al. (ICAICE 2024) LoRA piorou Whisper small, Rijal et al. (ICECCME 2025) ruído branco no treino, Zhong, Wu, He (EIT 2025) robustez e tempo (+6 more)

### Community 14 - "Figuras de dados e ruídos"
Cohesion: 0.23
Nodes (12): DC por locutor (|média|/desvio) por papel de split, Corpus LapsBM (laps_dev, laps_test), Offset DC forte nos locutores LapsBM (laps_dev/laps_test, até ~6.6) e quase nulo nos locutores LoRA, Splits LoRA (lora_train, lora_dev), Espectro médio de cada ruído (branco, rosa, marrom, babble), Tipos de ruído: branco (plano), rosa (queda suave), marrom (queda forte, ~-90 dB em 8 kHz), babble (energia em baixas freq., corte ~7.7 kHz), Espectrogramas: fala limpa vs misturas a 10 dB SNR por tipo de ruído, Ruído branco mascara mais as altas frequências; marrom preserva quase toda a estrutura da fala (+4 more)

### Community 15 - "Mistura OA e U-Net"
Cohesion: 0.25
Nodes (10): Matriz de decisão de técnicas, Módulo de supressão de distorção (DS), Observation adding (OA) baseline, 054 Wang, Zhao & Qian (ICASSP 2025), 055 Chien & Sun (APSIPA 2024) adversarial augmentation, H3: mistura com o original reduz o WER (confirmada, ganho modesto), Mistura com o original (observation adding, λ=0,5), Ronneberger, Fischer & Brox (2015) U-Net (+2 more)

### Community 16 - "Splits e Whisper small"
Cohesion: 0.18
Nodes (10): laps_dev, laps_test (bloqueado até o M05), lora_dev (CETUC, 0,30 h), splits_v2.csv (semente 0), demo.py (produto), laps_dev (10 locutores, 200 falas), laps_test (25 locutores, 500 falas, aberto uma vez), Radford et al. (2023) Whisper (+2 more)

### Community 17 - "Hipóteses H1-H3 do relatório"
Cohesion: 0.20
Nodes (10): H1: EDP reduz o WER (não confirmada), H2: U-Net reduz o WER (confirmada só para o sinal), Maheshwari et al. (2025) ASR benchmarking conversational, Perona & Malik (1990) anisotropic diffusion, PM seletivo, Ouvir não é entender (relatório final), Zhong, Wu & He (2025) EVAL-ASR, Mistura com o original (OA, λ=0,5) (+2 more)

### Community 18 - "Correção do DC e dependências"
Cohesion: 0.18
Nodes (10): Resultados obsoletos asr_small_3frentes (SNR inválido), Correção do deslocamento DC do LapsBM, Experimentos 08/nov Whisper tiny/base (pré-correção DC), jiwer (removido do requirements), Inspeção do repo HF falabrasil/cetuc, falabrasil/cetuc no Hugging Face (MIT, splits train/dev/test), huggingface_hub>=0.24, librosa>=0.10 (+2 more)

### Community 19 - "Painéis: EDP, mistura, Wiener"
Cohesion: 0.20
Nodes (10): Spectrogram panel: calor (babble 0 dB), 'calor' method (AMBIGUOUS: output nearly identical to noisy input), Spectrogram panel: mistura 0.5 (dry/wet mix), Mixing 0.5 of enhanced with noisy (visually ~unchanged from noisy), Spectrogram panel: PM seletivo, Selective PM method (little visible noise removal in babble 0 dB), Spectrogram panel: noisy input (babble 0 dB SNR), Babble noise at 0 dB SNR condition (+2 more)

### Community 20 - "LoRA (planejado, não feito)"
Cohesion: 0.28
Nodes (9): LoRA no Whisper, Hiperparâmetros iniciais do LoRA (M03), P4: ruído de treino do LoRA (branco, rosa, babble), 036 Gour et al. (CSSP 2023), 066 Niu et al. (ICAICE 2024) Mixer, 085 Liu & Qu (AINIT 2024) PEFT Whisper, 089 Speaker-adaptive mixture of LoRA experts (não lido), 100 Rijal et al. (ICECCME 2025) Whisper nepalês (+1 more)

### Community 21 - "EDPs Perona-Malik e Wiener"
Cohesion: 0.25
Nodes (8): 037 Riya et al. (2021) anisotropic diffusion denoising, Ruído babble, Perona-Malik (difusão anisotrópica), Perona & Malik (1990) Scale-space and edge detection, PM seletivo, PM vales, Filtro de Wiener (baseline), Wiener + PM seletivo

### Community 22 - "Resultados obsoletos tiny/small"
Cohesion: 0.31
Nodes (9): Whisper small: WER por condição e técnica de realce (IC 95%), Filtro de Wiener (realce), Difusão anisotrópica Perona-Malik (realce), Realce (Wiener, Perona-Malik) não reduz WER do Whisper small; sem realce é melhor em ruído (~39% vs ~45% Wiener a 10 dB; ~8-9% limpo), WER (taxa de erro de palavras), Whisper small, Whisper tiny: WER por condição e técnica de realce (IC 95%), Whisper tiny colapsa com ruído: WER ~22% limpo, ~100% a 10 dB, >110% a 0 dB; Wiener ajuda só a 10 dB (~84%) e piora limpo (~28%) (+1 more)

### Community 23 - "Métricas SNR, LSD, STOI"
Cohesion: 0.22
Nodes (5): lsd_db(), metricas(), snr_db(), stoi_ou_nan(), varredura_iteracoes()

### Community 24 - "Apresentação HTML (slides)"
Cohesion: 0.25
Nodes (8): Apresentação compilada (arquivo único offline), Áudios e figuras embutidos como data URI, Fonte dos slides (fonte.html), Slide Conclusão: meça no reconhecedor, Slide Produto e demonstração (demo.py, por fala), Slides Vocabulário (ruídos, SNR, técnicas, medidas), Slide Métodos: cinco rotas em paralelo, Slide Ouça: Soar mais limpo não é ser mais entendido

### Community 25 - "Problema e trabalhos futuros"
Cohesion: 0.25
Nodes (8): Problema: ASR pt-BR com ruído só em CPU, Pergunta: LoRA + ruído no Whisper tiny vs realçar antes, Beneficiários: estudantes, jornalistas, pesquisadores, Kwok, Yip & Chng (2024) two-stage regularization, Liu & Qu (2024) PEFT of Whisper, Ajuste fino do Whisper com LoRA e ruído (trabalho futuro), Niu et al. (2024) Mixer for far-field ASR, Rijal et al. (2025) Whisper finetuning on Nepali

### Community 26 - "Reprodução e run_lab"
Cohesion: 0.36
Nodes (4): Reprodução do estado atual (M00, 24/11/2026), benchmark(), main(), rodar_um()

### Community 27 - "Lição: STOI vs WER"
Cohesion: 0.29
Nodes (5): Slide A virada: qualidade vs WER, STOI, Taal et al. (2011) STOI, WER (word error rate), pystoi>=0.4

### Community 28 - "D9: sinal não prevê WER"
Cohesion: 0.29
Nodes (5): D9: melhorar SNR/STOI não implica reduzir WER, 091 O'Shaughnessy (IEEE THMS 2024) review, O'Shaughnessy (2024) Speech enhancement review, Taal et al. (2011) STOI, WER

### Community 29 - "Requisitos e relatório antigo"
Cohesion: 0.29
Nodes (6): coddef dataset, Equação do calor, Relatório: EDPs no espectrograma de fala pt-BR, Inconsistência da STFT, Requisito 8: apresentação técnica com demonstração, Requisitos do enunciado x evidência

### Community 30 - "Equação do calor e Perona-Malik"
Cohesion: 0.33
Nodes (4): equacao_calor(), fig_evolucao_edp(), perona_malik(), _vizinhos()

### Community 31 - "STFT, dB e fase"
Cohesion: 0.33
Nodes (4): espec_db_de_sinal(), fig_magnitude_fase(), istft(), para_db()

### Community 33 - "README e documentos-chave"
Cohesion: 0.33
Nodes (6): Gour et al. (CSSP 2023) Wiener baseline, README: Ouvir não é entender, Filtro de Wiener, O'Shaughnessy (IEEE THMS 2024), PROTOCOLO_EXPERIMENTAL.md, RELATORIO_FINAL.docx

### Community 34 - "Estado atual e modelo U-Net"
Cohesion: 0.33
Nodes (6): Estado atual (M00), Próxima tarefa: M01 (problema, divisão dev/test) e M03 (custo do LoRA), modelos/unet_v1/best.pt, CETUC (FalaBrasil), Ronneberger, Fischer & Brox (2015) U-Net, U-Net de realce (máscara, 1,94 M parâmetros)

### Community 35 - "Esquecimento catastrófico"
Cohesion: 0.67
Nodes (4): Esquecimento catastrófico, Replay de dado limpo no lote, M04: treinos limpo vs ruído, 080 Kwok, Yip & Chng (IALP 2024) two-stage regularization

### Community 36 - "Perfil espectral"
Cohesion: 0.50
Nodes (3): Espectro, fig_perfil_espectral(), stft()

### Community 37 - "Matriz bibliográfica"
Cohesion: 0.67
Nodes (3): Bibliografia e matriz (Módulo MB), CONTEXTO_MESTRE.md, 099 VoiceX (Bouchelligua 2026) reserva

### Community 38 - "Fala lida e avaliação ASR"
Cohesion: 0.67
Nodes (3): 059 Maheshwari et al. (ICASSP 2025), 068 Zhong, Wu & He (EIT 2025) EVAL-ASR, R4: LapsBM é fala lida

### Community 39 - "Painel limpo e escala"
Cohesion: 0.67
Nodes (3): Colorbar: dB scale -80..0 (0 = clean maximum), Spectrogram panel: clean speech reference, Clean speech reference (harmonics visible ~1-4.2 s)

## Ambiguous Edges - Review These
- `Spectrogram panel: calor (babble 0 dB)` → `'calor' method (AMBIGUOUS: output nearly identical to noisy input)`  [AMBIGUOUS]
  docs/figuras/espectrogramas_babble0_paineis/calor.png · relation: references
- `dev_lambda WER babble (Whisper small, unet vs mistura@0.3/0.5/0.7)` → `X-axis labeled 'ruido branco' despite babble filename (AMBIGUOUS labeling)`  [AMBIGUOUS]
  docs/resultados/dev_lambda/wer_babble.png · relation: references

## Knowledge Gaps
- **87 isolated node(s):** `Inconsistência da STFT`, `Equação do calor`, `coddef dataset`, `faster-whisper (Whisper small)`, `Ruído babble` (+82 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 212 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `README: Ouvir não é entender` connect `README e documentos-chave` to `Treino U-Net e registro MLflow`, `Benchmark ASR (benchmark_asr.py)`, `Análise de dados e áudios do glossário`, `Exploração dos datasets FalaBrasil`, `Geração do relatório .docx`, `Contexto e canvas do projeto`, `Slides: hipóteses e dados`, `Correção do DC e dependências`, `Apresentação HTML (slides)`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **What connects `Inconsistência da STFT`, `Equação do calor`, `coddef dataset` to the rest of the system?**
  _87 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Treino U-Net e registro MLflow` be split into smaller, more focused modules?**
  _Cohesion score 0.06610259122157588 - nodes in this community are weakly interconnected._
- **Why does `Pipeline STFT -> dB -> EDP -> ISTFT (fase original)` connect `Requisitos e relatório antigo` to `Núcleo do edp_lab`, `EDPs Perona-Malik e Wiener`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._
- **Should `Benchmark ASR (benchmark_asr.py)` be split into smaller, more focused modules?**
  _Cohesion score 0.062310949788263764 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Spectrogram panel: calor (babble 0 dB)` and `'calor' method (AMBIGUOUS: output nearly identical to noisy input)`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._
- **What is the exact relationship between `dev_lambda WER babble (Whisper small, unet vs mistura@0.3/0.5/0.7)` and `X-axis labeled 'ruido branco' despite babble filename (AMBIGUOUS labeling)`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._