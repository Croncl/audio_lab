# Ouvir não é entender: redução de ruído antes do reconhecimento de fala em português, só com CPU

::: {custom-style="Cabecalho"}
**Autor:** Cristovão Lacerda Cronje (com auxílio de IA; ver Declaração de uso de IA)\
**Disciplina:** Aprendizado Profundo, Bacharelado em Tecnologia da Informação\
**Data:** 30/11/2026\
**Código e dados de resultado:** https://github.com/Croncl/edp_audio_lab
:::


## Resumo

Transcrever fala gravada em ambientes ruidosos continua difícil quando só se dispõe de CPU e não se quer enviar o áudio para a nuvem. Uma ideia comum é limpar o áudio antes de transcrever. Este trabalho testa essa ideia em português brasileiro com o reconhecedor Whisper (`small`, via faster-whisper) e quatro famílias de pré-processamento: equações diferenciais parciais (EDPs) de difusão aplicadas ao espectrograma (calor e Perona-Malik, inclusive uma variante seletiva), filtro de Wiener, uma U-Net de máscara treinada no projeto (1,9 milhão de parâmetros, 30 épocas em CPU) e a mistura do áudio realçado com o original. Os dados são os corpora públicos LapsBM e CETUC (FalaBrasil), com ruído sintético branco, de várias vozes (babble) e marrom (os três tipos presentes no treino da U-Net, que nunca ouviu os locutores do LapsBM), e uma divisão sem vazamento de locutor nem de frase. A U-Net é a melhor técnica em qualidade do sinal: com ruído branco a 0 dB, eleva o SNR (relação sinal-ruído) de 0 para 10,4 dB e o STOI de 0,572 para 0,704. Mesmo assim, **nenhuma técnica de realce usada sozinha reduziu o erro de palavras (WER) do Whisper com ruído**. Com várias vozes a 0 dB, a U-Net piorou o WER de 53,8% para 70,1% nos dados de desenvolvimento. Misturar metade do áudio da U-Net com metade do original (λ = 0,5, escolhido no `laps_dev`) inverte o efeito: na avaliação final, em 500 falas de 25 locutores nunca usados em escolhas, a mistura reduziu o WER em todas as condições com ruído branco ou babble de 10 dB para baixo, com intervalo de confiança excluindo zero (babble a 0 dB: 54,8% → 50,5%; branco a 0 dB: 33,1% → 29,5%), enquanto a U-Net sozinha piorou (70,7% e 40,9%). O ganho é modesto (−6% a −12% relativos). A conclusão é que melhorar o sinal não implica reconhecer melhor, de acordo com a literatura recente (WANG; ZHAO; QIAN, 2025; O'SHAUGHNESSY, 2024).

**Palavras-chave:** reconhecimento de fala; realce de fala; U-Net; Whisper; equações diferenciais parciais; português brasileiro.

```{=openxml}
<w:p><w:r><w:t>@@SUMARIO@@</w:t></w:r></w:p>
```

## 1. Introdução

### 1.1 Problema e usuários
Estudantes, jornalistas, pesquisadores e pequenas equipes precisam transcrever entrevistas, aulas e reuniões gravadas em ambientes ruidosos. Muitos não têm GPU, não podem pagar serviços em nuvem ou não podem enviar o áudio para terceiros por privacidade. Para eles, a transcrição tem de rodar localmente, em CPU.

O ruído piora muito o reconhecimento. Com o Whisper `small`, o WER no LapsBM sobe de 8,5% no áudio limpo para 38,4% com ruído branco a 0 dB e para 53,8% com ruído de várias vozes a 0 dB (`docs/resultados/asr_v3_branco.csv`, `asr_v3_babble.csv`).

### 1.2 Por que usar aprendizado profundo
Regras fixas não transcrevem fala: a variação entre vozes, sotaques e condições acústicas exige modelos aprendidos. O reconhecedor é um modelo neural pré-treinado (Whisper). Para o realce, o projeto treina uma rede própria (U-Net) e a compara com métodos clássicos que servem de baseline: o filtro de Wiener e as EDPs de difusão.

### 1.3 Pergunta e hipóteses
**Pergunta:** reduzir o ruído antes do Whisper diminui o erro de transcrição?

- **H1 (EDP):** tratar o espectrograma como imagem e suavizá-lo com uma EDP de difusão reduz o ruído e, com isso, o WER.
- **H2 (rede neural):** uma máscara aprendida (U-Net) remove mais ruído que os métodos clássicos e reduz o WER.
- **H3 (mistura):** somar o áudio realçado ao original, em proporção ajustada, recupera parte da informação que o realce apaga e reduz o WER (WANG; ZHAO; QIAN, 2025).

**Critério de sucesso definido no início:** reduzir o WER em 10% (relativo) com SNR de até 10 dB, sem piorar o áudio limpo.


## 2. Trabalhos relacionados

**Realce antes do ASR.** Wang, Zhao e Qian (2025) mostram que um realce neural (BSRNN) colocado antes do Whisper piorou o WER nos três tamanhos testados no CHiME-4 real: no `tiny`, de 35,03% para 40,91%. Somar o áudio realçado ao original com um peso ajustado (*observation adding*, OA, proposto por Iwamoto et al. (2022) apud Wang, Zhao e Qian (2025)) recuperou o desempenho (26,24%), e um módulo treinado de supressão de distorção ajudou ainda mais. A revisão de O'Shaughnessy (2024) resume que usar fala realçada como pré-processamento de ASR frequentemente degrada a acurácia. Essas duas referências sustentam a pergunta deste trabalho e motivaram a técnica de mistura (H3).

**Baselines clássicos.** Gour et al. (2023) compararam sete métodos clássicos de realce e encontraram o Wiener entre os melhores em qualidade do sinal, sem avaliar ASR. Isso justifica o Wiener como baseline.

**EDPs de difusão.** A difusão anisotrópica de Perona e Malik (1990) suaviza regiões homogêneas e preserva bordas. Aqui ela é aplicada ao espectrograma em dB, tratado como imagem.

**Avaliação de ASR.** Maheshwari et al. (2025) mostram que benchmarks de fala lida superestimam o desempenho em conversa real, o que limita a generalização deste trabalho (o LapsBM é fala lida). Zhong, Wu e He (2025) defendem reportar robustez a ruído e custo junto com a acurácia, o que este trabalho faz (WER por condição e tempo em CPU).

**Adaptar o próprio reconhecedor.** O ajuste fino do Whisper é a alternativa ao realce, tratada aqui como trabalho futuro (seção 11). Liu e Qu (2024) reduziram o WER médio do Whisper Large-v2 de 40,39% para 21,40% com LoRA (Low-Rank Adaptation: ajuste fino só de partes pequenas do modelo, mantendo os pesos originais congelados). Niu et al. (2024), porém, viram o LoRA piorar o Whisper `small` em campo distante (46,98% para 52,65%). Kwok, Yip e Chng (2024) alertam para o esquecimento catastrófico (o modelo perde parte do que já sabia) no ajuste completo, e Rijal et al. (2025) obtiveram ganho modesto (e nulo no `tiny`) ao treinar com ruído branco.


## 3. Dados

Table: Tabela 1. Corpora usados.

| Corpus | Uso | Locutores | Falas | Horas | Licença |
|---|---|---|---|---|---|
| LapsBM (FalaBrasil) | avaliação (`laps_dev`, `laps_test`) | 35 | 700 | 0,9 | MIT |
| CETUC (FalaBrasil) | treino da U-Net | 8 treino + 3 validação | 8.000 + 3.000 | 11,3 + 4,6 | MIT |

::: {custom-style="FonteTabela"}
Fonte: FalaBrasil (https://github.com/falabrasil/speech-datasets).
:::

Os áudios foram convertidos para 16 kHz mono (`preparar_dados.py`) e os textos normalizados nos dois lados (minúsculas, sem pontuação, números por extenso; `textutil.py`).

**Qualidade dos dados.**

- O LapsBM foi gravado em ambiente não controlado: o "limpo" já tem ruído próprio.
- O LapsBM tem **deslocamento DC grande**: a razão DC/desvio vai até 6,6 entre os locutores (`docs/resultados/dados/dc_por_locutor.csv`). Isso distorcia o SNR dos primeiros experimentos e foi corrigido removendo a média de cada sinal (Apêndice A).
- As referências têm erros de digitação (por exemplo, "quatoze"), então o WER nunca chega a zero.
- Duração das falas: 4,41 s em média no `laps_dev` e 4,72 s no `laps_test` (`docs/resultados/dados/resumo_dados.txt`).

**Vazamento encontrado e divisão adotada** (`docs/PROTOCOLO_EXPERIMENTAL.md`, `data/manifests/splits_v2.csv`, gerado por `gerar_splits.py` com semente 0):

- No CETUC, cada locutor lê as mesmas ~1.000 frases: a divisão só por locutor deixaria 100% das frases de validação no treino.
- 665 das 700 frases do LapsBM (95%) também aparecem no CETUC.
- O LapsBM foi dividido por locutor em `laps_dev` (10 locutores, 200 falas, 0,24 h), para escolhas e ajustes, e `laps_test` (25 locutores, 500 falas, 0,66 h), aberto **uma única vez** com a configuração congelada. As frases dos dois conjuntos são disjuntas.


## 4. Métodos

### 4.1 Fluxo
Cada fala ruidosa segue uma rota por vez até o Whisper; as rotas são comparadas entre si, não encadeadas (Figura 1).

![Figura 1. Rotas comparadas: a mesma fala ruidosa segue cada rota separadamente até o Whisper small, e o WER e o CER de cada rota são comparados com IC 95%. Fonte: o autor (`figura_fluxo.py`).](figuras/fluxo_rotas.png){width=16cm}

Nas rotas com STFT, o realce age só na magnitude:

$$\mathrm{STFT}(y) = A \, e^{j\varphi} \quad \Longrightarrow \quad \hat{y} = \mathrm{ISTFT}\big(f(A) \, e^{j\varphi}\big)$$

em que $A$ é a magnitude, $\varphi$ é a fase original de $X$ e $f$ é a EDP, o Wiener ou a máscara da U-Net. A mistura é feita na forma de onda: $\hat{y}_{\text{mist}} = \lambda \, \hat{y}_{\text{U-Net}} + (1 - \lambda)\, y$.

STFT a 16 kHz, janela de Hann de 512 amostras (32 ms), passo de 128 (8 ms). Só a magnitude é processada; a fase original é mantida. Antes do Whisper, o áudio realçado é igualado em energia (RMS) ao de entrada.

### 4.2 EDPs de difusão no espectrograma
O espectrograma em dB, `u(t,f)`, é tratado como imagem e evolui por um esquema explícito de diferenças finitas:

- **Calor:** `∂u/∂τ = D·Δu`, com D = 0,2 (estável para D ≤ 0,25). Suaviza igualmente em todo lugar.
- **Perona-Malik:** `∂u/∂τ = div(c(|∇u|)·∇u)`, com `c(g) = exp(−(g/κ)²)` e κ = 10 dB. Suaviza regiões lisas e preserva bordas (harmônicos).
- **PM seletivo:** Perona-Malik multiplicado por uma máscara que vale ≈ 1 perto do piso de ruído estimado (margem de 8 dB) e ≈ 0 na fala. A margem e o κ foram escolhidos numa varredura (Apêndice B).
- **PM vales:** age só nos pontos ≥ 10 dB abaixo do máximo local em frequência.

### 4.3 Filtro de Wiener (baseline)
Estima o ruído nos 10% de quadros de menor energia, supõe ruído estacionário e aplica o ganho `G = ξ/(1+ξ)`, com `ξ = max(Py/Pn − 1, 0)`, piso de ganho 0,1 e suavização temporal. Também foi combinado com PM (`wiener+pm`, `wiener+pm_sel`).

### 4.4 U-Net de máscara (modelo treinado no projeto)

- **Entrada:** espectrograma em dB normalizado, `(20·log10(|X|+1e-5) + 20) / 40`. **Saída:** máscara em [0, 1] do mesmo tamanho, multiplicada por `|X|`.
- **Arquitetura** (`treino/modelo.py`): U-Net 2D de 4 níveis (RONNEBERGER; FISCHER; BROX, 2015). Cada nível tem duas convoluções 3×3 com BatchNorm e LeakyReLU, max-pooling na descida e convolução transposta na subida, conexões de atalho e saída 1×1 com sigmoide. 16 canais na primeira camada; **1.942.289 parâmetros**.
- **Dados de treino** (`treino/dados.py`): CETUC, trechos de 3 s; ruído gerado a cada passo (branco, rosa, marrom e babble de 6 locutores), com SNR sorteado em [−5, 20] dB. Validação com 400 trechos fixos.
- **Perda:** erro absoluto em dB (÷40) mais erro absoluto na magnitude comprimida (potência 0,3).
- **Treino** (`treino/treinar.py`): AdamW (lr 1e-3, decaimento de pesos 1e-4) com OneCycle, corte de gradiente em 5,0, lote de 16, 250 passos por época, 30 épocas, semente fixa. Parada antecipada com paciência 8, que não disparou. O melhor modelo é o da época 25 (perda de validação 0,236).
- **Custo:** CPU AMD Ryzen 7 H 255, ~8 a 9 min por época, ~4,5 h de treino efetivo.

Table: Tabela 2. Treino da U-Net: perdas e ganho de SNR na validação ao longo das épocas.

| Época | Perda treino | Perda validação | Ganho de SNR na validação |
|---|---|---|---|
| 1 | 0,430 | 0,400 | +5,6 dB |
| 10 | 0,231 | 0,243 | +9,7 dB |
| 25 (melhor) | 0,215 | 0,236 | +10,0 dB |
| 30 | 0,212 | 0,238 | +10,0 dB |

::: {custom-style="FonteTabela"}
Fonte: o autor (`treino/treinar.py`).
:::

As perdas de treino e de validação ficam próximas (diferença de ~0,03), sem sinal de sobreajuste; a curva estabiliza por volta da época 20.

### 4.5 Mistura com o original (OA)
`áudio' = λ·unet(x) + (1 − λ)·x`, com λ ∈ [0, 1], seguindo o *observation adding* (IWAMOTO et al., 2022 apud WANG; ZHAO; QIAN, 2025). Não exige treino. O λ é escolhido **só no `laps_dev`**, entre {0,3; 0,5; 0,7}.

### 4.6 Reconhecedor
Whisper `small` (RADFORD et al., 2023) via faster-whisper, em CPU com int8 (pesos em inteiros de 8 bits, mais rápido em CPU), idioma fixo em português, *beam* 5 (a busca mantém as 5 transcrições parciais mais prováveis a cada passo), sem condicionar no texto anterior. O `tiny` foi descartado nos testes iniciais porque alucinava com ruído (Apêndice A).


## 5. Protocolo experimental

- **Ruído** (`ruido_det.py`): branco, babble (soma de 6 falas de outros locutores do mesmo conjunto) e marrom (1/f²). Os três tipos estavam no treino da U-Net; o marrom não foi usado na escolha do λ. Semente determinística por (fala, tipo, SNR); o SNR real de cada mistura é medido, e o código falha se desviar mais de 0,05 dB (desvio máximo medido: 0,0000 dB em 320 misturas).
- **Condições:** limpo; branco e babble a 20, 10, 5 e 0 dB; marrom a 10, 5 e 0 dB (12 condições).
- **Métricas de reconhecimento:** WER (taxa de erro de palavras), CER (taxa de erro de caracteres) e decomposição em substituições, remoções e inserções (S/D/I).
- **Métricas de sinal:** SNR (relação sinal-ruído, em dB), distância log-espectral (LSD) e STOI (inteligibilidade estimada para ouvintes humanos, validada por Taal et al. (2011) com testes de escuta, não com reconhecedores).
- **Custo:** fator de tempo real do realce e do Whisper em CPU (tempo de processamento dividido pela duração do áudio: 0,15 significa 1 min de áudio processado em 9 s).
- **Estatística:** IC 95% por bootstrap pareado com 2.000 reamostras por fala (mesmas falas e mesmo ruído em todas as técnicas). Um efeito só é chamado de melhora ou piora se o IC da diferença não incluir zero. Não há correção para comparações múltiplas: um efeito isolado com IC encostando no zero é tratado como indício.
- **Hardware:** AMD Ryzen 7 H 255 (16 threads), 41 GB de RAM, sem GPU utilizável; Linux, Python 3.12.


## 6. Resultados

### 6.1 Resultados de desenvolvimento (35 locutores, anteriores à divisão v2)
Estes resultados guiaram o desenvolvimento. Usam os 35 locutores do LapsBM, inclusive os do `laps_test`, então **não são o resultado final**. Foram reproduzidos em 24/11/2026 (`docs/resultados/m00_reproducao.md`).

Table: Tabela 3. Qualidade do sinal com ruído branco, desenvolvimento (35 falas; SNR em dB / STOI).

| Entrada | Sem filtro | Wiener | Wiener+PM seletivo | U-Net |
|---|---|---|---|---|
| 0 dB | 0,0 / 0,572 | 6,3 / 0,602 | 8,7 / 0,612 | **10,4 / 0,704** |
| 5 dB | 5,0 / 0,675 | 10,8 / 0,701 | 12,4 / 0,708 | **12,6 / 0,765** |
| 10 dB | 10,0 / 0,771 | 15,0 / 0,787 | **15,8** / 0,790 | 14,5 / **0,817** |
| 20 dB | **20,0 / 0,910** | 21,9 / 0,905 | 21,2 / 0,900 | 17,3 / 0,895 |

::: {custom-style="FonteTabela"}
Fonte: o autor (`docs/resultados/unet/resumo.csv`).
:::

Entre as EDPs sozinhas (ruído branco a 10 dB; `docs/resultados/benchmark_qualidade_35locutores.csv`): calor 5,50 dB / 0,757 (piora), Perona-Malik 9,62 / 0,772 (neutro), PM seletivo 11,67 / 0,784 (melhor EDP) e PM vales 9,31 / 0,763 (piora), contra 10,04 / 0,774 sem filtro.

Table: Tabela 4. WER (%) do Whisper `small`, desenvolvimento (70 falas).

| Técnica | Limpo | Branco 10 dB | Branco 0 dB | Babble 10 dB | Babble 0 dB |
|---|---|---|---|---|---|
| sem filtro | 8,5 | 12,6 | 38,4 | 10,4 | 53,8 |
| Perona-Malik | 8,4 | 14,1 (piora) | 39,6 | 12,2 (piora) | 53,8 |
| PM seletivo | 8,2 | 13,6 | 37,4 | 11,4 | 57,9 |
| Wiener | 7,4 | 13,9 | 40,5 | 11,7 | 66,1 (piora) |
| Wiener+PM seletivo | 8,2 | 13,6 | 39,4 | 10,7 | 60,8 (piora) |
| U-Net | 7,4 | 13,9 | 43,8 | 12,2 | 70,1 (piora) |

::: {custom-style="FonteTabela"}
Fonte: o autor (`docs/resultados/asr_v3_branco.csv`, `asr_v3_babble.csv`, `asr_v2_*.csv`).
:::

"Piora" indica IC 95% da diferença para "sem filtro" acima de zero. Nenhuma técnica reduziu o WER com ruído. No áudio limpo, a U-Net deu 8,5% → 7,4% com IC [−2,3; −0,1], mas na reprodução de 24/11 o mesmo efeito saiu com IC [−2,4; +0,1], que inclui o zero: é indício, não resultado.

### 6.2 Ajuste da mistura no `laps_dev`
Na Tabela 5, entre colchetes, a diferença para "sem filtro" com IC 95%; em negrito, IC que não inclui zero.

Table: Tabela 5. WER (%) no `laps_dev` para a escolha do λ (200 falas, 10 locutores; Whisper `small`).

| Técnica | Limpo | Branco 10 | Branco 5 | Branco 0 | Babble 10 | Babble 5 | Babble 0 | Média com ruído |
|---|---|---|---|---|---|---|---|---|
| sem filtro | 7,6 | 11,9 | 20,2 | 40,6 | 10,5 | 17,8 | 59,5 | 26,73 |
| U-Net | 7,3 | 13,2 | **25,2** [+5,0] | **48,8** [+8,2] | 10,9 | **25,5** [+7,7] | **72,6** [+13,1] | 32,69 |
| mistura λ = 0,3 | 7,6 | **10,3** [−1,6] | 19,6 | **38,4** [−2,2] | 10,1 | 17,1 | **56,4** [−3,1] | 25,32 |
| mistura λ = 0,5 | 7,4 | **10,0** [−1,9] | 18,9 | **37,1** [−3,5] | 9,8 | 18,0 | 56,9 | **25,13** |
| mistura λ = 0,7 | 7,3 | 10,7 | 19,5 | 38,3 | 9,9 | 17,3 | 56,9 | 25,43 |

::: {custom-style="FonteTabela"}
Fonte: o autor (`docs/resultados/dev_lambda/resumo_*.csv`).
:::

**Escolha: λ = 0,5**, pelo critério de menor WER médio nas seis condições com ruído. As diferenças entre os três valores de λ são pequenas (25,13 a 25,43) e o resultado não é sensível à escolha. O λ foi congelado antes de abrir o `laps_test`.

**Leitura.** A U-Net sozinha repete o padrão dos resultados de desenvolvimento: piora o WER com 5 e 0 dB nos dois ruídos. A mistura com o original inverte o efeito: nas três versões, o WER fica abaixo de "sem filtro" em quase todas as condições com ruído, com IC excluindo zero em parte delas. A única exceção é λ = 0,5 com babble a 5 dB (18,0% contra 17,8%, sem diferença clara). Como o λ foi escolhido nestes mesmos dados e há várias comparações, esses números são otimistas: a confirmação vem do `laps_test` (seção 6.3).

**Por que a U-Net piora: as remoções.** Com babble a 0 dB, a decomposição do erro mostra que a U-Net quase dobra as **remoções** (palavras que o Whisper deixou de reconhecer), de 11,4% para 20,1%, enquanto as inserções ficam iguais (10,4% e 10,3%). Isso apoia a hipótese de que a máscara apaga trechos de fala. A mistura devolve essas palavras (remoções de 10,7%).

### 6.3 Avaliação final no `laps_test` (500 falas, aberto uma vez)
Rodada única, com tudo congelado antes: técnicas, λ = 0,5, semente do ruído e modelo. São 500 falas de 25 locutores (39,3 min de áudio), em 12 condições e 5 técnicas. Fonte: `docs/resultados/test_v2/resumo_{branco,babble,marrom}.csv` (gerados por `juntar_laps_test.py`); qualidade em `docs/resultados/test_v2/qualidade_resumo.csv`. Δ = diferença de WER, em pontos, contra "sem filtro", com IC 95% por bootstrap pareado; ↓ = melhora com IC excluindo zero, ↑ = piora com IC excluindo zero.

**WER (%) no `laps_test`.** No limpo: sem filtro 6,4; PM seletivo 6,4; Wiener+PM seletivo 6,6; U-Net 6,2; mistura 6,6 (nenhuma diferença clara). Com ruído, os valores estão na Tabela 6.

Table: Tabela 6. WER (%) no `laps_test` com ruído (500 falas, 25 locutores; Whisper `small`).

| Ruído | SNR | Sem filtro | PM seletivo | Wiener+PM sel. | U-Net | Mistura 0,5 |
|---|---|---|---|---|---|---|
| branco | 20 | 7,2 | 7,0 | 7,1 | 7,4 | 6,9 |
| branco | 10 | 10,0 | 10,3 | 10,5 | 11,1 ↑ | 9,3 ↓ |
| branco | 5 | 17,1 | 16,3 | 16,6 | 20,6 ↑ | 15,1 ↓ |
| branco | 0 | 33,1 | 32,0 | 35,6 ↑ | 40,9 ↑ | 29,5 ↓ |
| babble | 20 | 6,7 | 6,4 | 6,5 | 6,4 | 6,3 ↓ |
| babble | 10 | 9,3 | 9,4 | 10,6 ↑ | 10,6 ↑ | 8,7 ↓ |
| babble | 5 | 17,9 | 18,8 ↑ | 21,6 ↑ | 24,7 ↑ | 16,8 ↓ |
| babble | 0 | 54,8 | 56,0 | 64,3 ↑ | 70,7 ↑ | 50,5 ↓ |
| marrom | 10 | 6,6 | 6,4 | 6,6 | 6,5 | 6,4 |
| marrom | 5 | 6,2 | 6,5 | 6,8 ↑ | 6,4 | 6,2 |
| marrom | 0 | 6,5 | 6,1 ↓ | 6,8 | 6,6 | 6,4 |

::: {custom-style="FonteTabela"}
Fonte: o autor (`docs/resultados/test_v2/resumo_{branco,babble,marrom}.csv`).
:::

![Figura 2. WER por condição com ruído babble no `laps_test` (500 falas); barras = IC 95%. Fonte: o autor (`juntar_laps_test.py`).](resultados/test_v2/wer_babble.png){width=14cm}

**Δ da mistura contra sem filtro (pontos, IC 95%):** branco 10 dB −0,77 [−1,41; −0,18]; 5 dB −2,01 [−2,96; −0,99]; 0 dB −3,55 [−4,92; −2,21]; babble 20 dB −0,39 [−0,78; −0,02]; 10 dB −0,54 [−1,09; −0,04]; 5 dB −1,08 [−1,88; −0,31]; 0 dB −4,31 [−6,24; −2,54]. Em termos relativos, a redução foi de 7,7%, 11,7% e 10,7% (branco 10, 5 e 0 dB) e de 5,8%, 6,1% e 7,9% (babble 10, 5 e 0 dB). **Δ da U-Net:** de +1,00 (branco 10 dB) a +15,86 [+13,28; +18,63] (babble 0 dB).

**Decomposição do erro (babble a 0 dB, % das palavras de referência).** Sem filtro: S 32,9 / D 11,9 / I 10,0. U-Net: 41,2 / 18,1 / 11,4. Mistura: 31,6 / 9,4 / 9,5. Repete-se o padrão do `laps_dev`: a U-Net aumenta muito as remoções (palavras perdidas), e a mistura as reduz abaixo de "sem filtro". O CER segue o mesmo sentido (sem filtro 35,0%, U-Net 48,4%, mistura 31,0%).

![Figura 3. Decomposição do erro com babble a 0 dB no `laps_test` (substituições, remoções e inserções, em % das palavras de referência). Fonte: o autor (`figuras_resultados.py`).](figuras/sdi_babble0.png){width=14cm}

**Fala a fala.** O efeito médio esconde muita variação entre falas (Figura 4). Com babble a 0 dB, a mistura reduziu o número de erros em 201 falas e aumentou em 135; a U-Net reduziu em 121 e aumentou em 319.

![Figura 4. Número de falas (de 500) com menos, o mesmo número ou mais erros que sem filtro, para a mistura 0,5 e para a U-Net. Fonte: o autor (`figuras_resultados.py`).](figuras/por_fala.png){width=16cm}

**Ruído marrom (presente no treino da U-Net, fora da escolha do λ).** O Whisper praticamente não é afetado: o WER fica entre 6,2% e 6,6% mesmo a 0 dB, contra 6,4% no limpo. Uma explicação provável, não testada à parte, é que o ruído marrom concentra a energia nas frequências mais baixas, abaixo da maior parte da informação da fala, e o SNR é medido na banda inteira. Por isso esta condição não permite avaliar a generalização das técnicas para ASR. Os dois "efeitos" com IC excluindo zero (PM seletivo −0,46 a 0 dB; Wiener+PM +0,58 a 5 dB) têm menos de 1 ponto e, entre cerca de 50 comparações sem correção, são compatíveis com acaso.

**Qualidade do sinal no `laps_test`** (Tabela 7).

Table: Tabela 7. Qualidade do sinal no `laps_test` (SNR em dB / STOI).

| Ruído | Entrada | Sem filtro | PM seletivo | Wiener+PM sel. | U-Net | Mistura 0,5 |
|---|---|---|---|---|---|---|
| branco | 0 dB | 0,0 / 0,60 | 2,0 / 0,62 | 8,7 / 0,64 | 10,4 / 0,74 | 5,0 / 0,66 |
| branco | 10 dB | 10,0 / 0,79 | 11,6 / 0,80 | 15,8 / 0,81 | 14,9 / 0,85 | 13,6 / 0,82 |
| babble | 0 dB | 0,0 / 0,55 | 0,4 / 0,55 | 1,3 / 0,55 | 4,4 / 0,61 | 2,8 / 0,59 |
| babble | 10 dB | 10,0 / 0,78 | 10,1 / 0,78 | 10,9 / 0,78 | 12,4 / 0,83 | 12,0 / 0,81 |
| marrom | 0 dB | 0,0 / 0,97 | 0,1 / 0,96 | 0,3 / 0,94 | 15,5 / 0,94 | 5,6 / 0,97 |

::: {custom-style="FonteTabela"}
Fonte: o autor (`docs/resultados/test_v2/qualidade_resumo.csv`).
:::

A U-Net continua a melhor em SNR e STOI com branco e babble, e a mistura fica no meio do caminho entre ela e o sinal sem filtro. Mesmo assim, é a mistura, e não a U-Net, que reduz o WER. A ordem das técnicas pela qualidade do sinal não é a ordem pelo erro de transcrição (Figura 5).

![Figura 5. Ganho de STOI (eixo x) contra variação do WER (eixo y), ambos em relação a sem filtro; cada ponto é uma técnica numa condição (branco e babble a 0, 5 e 10 dB), com IC 95%. Fonte: o autor (`figuras_resultados.py`).](figuras/qualidade_vs_wer.png){width=15cm}

### 6.4 Custo em CPU
Whisper `small` em int8 com 16 threads: 3,4 min para 22 min de áudio, fator 0,15 (`docs/resultados/m00_reproducao.md`). No `laps_test` (branco a 5 dB, 2.358 s de áudio, 16 threads; `resultados_asr/test/branco_5/falas_small.csv`), o realce custa uma fração pequena da transcrição. Fator de tempo real do realce: PM seletivo 0,006; Wiener+PM seletivo 0,005; U-Net 0,008. A mistura reaproveita a saída da U-Net, então custa o mesmo que ela (0,008) mais uma soma. O Whisper `small` tem fator 0,150 em todas as técnicas. Na demonstração, uma fala de 4,1 s levou 0,07 s de U-Net e cerca de 0,6 s de Whisper por versão.


## 7. Discussão

**H1 (EDP) não se confirmou.** A EDP certa melhora um pouco o sinal: o PM seletivo deu +1,6 dB de SNR a 10 dB, porque age só onde há ruído. A equação do calor piora, porque espalha a energia dos harmônicos para os vales. Nenhuma EDP reduziu o WER, e o Perona-Malik puro chegou a piorá-lo a 10 dB. Funcionando como regularizador de imagem, a EDP alisa o espectrograma, mas não baixa o nível do ruído de fundo. Depois da U-Net, ela não acrescenta nada.

**H2 (U-Net) se confirmou para o sinal e não para o reconhecimento.** A U-Net é a melhor técnica em SNR e STOI com ruído forte e é a que mais piora o WER com várias vozes a 0 dB (+16,3 pontos no desenvolvimento e +15,9 no `laps_test`). Hipóteses para essa contradição aparente, não testadas: (a) o Whisper foi treinado com muito áudio ruidoso e já separa a fala do ruído melhor que uma máscara que só atenua; (b) a máscara introduz artefatos (fala "esburacada", ruído musical) que o Whisper não viu no treino; (c) com babble, fala e ruído ocupam o mesmo espectro, então a máscara apaga também partes da fala, e uma palavra faltando custa mais ao reconhecedor que um ruído constante. Esse padrão concorda com Wang, Zhao e Qian (2025) e com O'Shaughnessy (2024). A Figura 6 ilustra a hipótese (c) numa fala do `laps_dev`.

![Figura 6. Espectrogramas de uma fala do `laps_dev` com babble a 0 dB (limpo, ruidoso e após cada técnica), na mesma escala de cor, com a transcrição e o WER de cada versão. Exemplo ilustrativo; a conclusão vem das 500 falas do `laps_test`. Fonte: o autor (`figura_espectrogramas.py`).](figuras/espectrogramas_babble0.png){width=16cm}

**H3 (mistura) se confirmou, com ganho modesto.** No `laps_dev`, λ = 0,5 teve o menor WER médio com ruído (25,13% contra 26,73% sem filtro e 32,69% com a U-Net). No `laps_test`, aberto uma única vez com λ congelado, a mistura reduziu o WER em todas as condições de branco e babble a 10 dB ou menos, sempre com IC excluindo zero, e não piorou o limpo de forma clara (+0,23 [−0,13; +0,58]). A decomposição do erro sugere o mecanismo: a máscara da U-Net apaga trechos de fala (as remoções quase dobram em babble a 0 dB), e devolver metade do sinal original repõe essas pistas, mantendo parte da atenuação do ruído. É o mesmo efeito relatado por Wang, Zhao e Qian (2025) para o Whisper em inglês, aqui reproduzido em português com outro modelo de realce. O ganho relativo (6% a 12%) ficou perto, mas só em parte acima, do critério inicial de −10%.

**SNR e STOI não preveem o WER.** Elas medem a distância ao sinal limpo, que é o que interessa ao ouvido humano, mas não o que interessa ao reconhecedor. Para quem transcreve, a recomendação prática é não entregar ao Whisper o áudio realçado puro. Se houver realce, ele deve ser misturado ao original (λ ≈ 0,5), o que deu um ganho pequeno e consistente com branco e babble, a custo desprezível perto do próprio Whisper. Sem ruído, ou com ruído que quase não atrapalha o Whisper (marrom), não há ganho, e o realce pode ser omitido.


## 8. Produto

O produto é o script `demo.py`, que roda tudo localmente em CPU. Ele grava do microfone (`--gravar SEG`, via `sounddevice` ou, se ausente, `pw-record` do PipeWire) ou carrega um arquivo de áudio, converte para 16 kHz mono e, opcionalmente, adiciona ruído controlado (`--ruido branco|babble|marrom --snr X`; o babble usa falas do `laps_dev`, nunca do `laps_test`). Depois transcreve três versões com o Whisper `small`: sem filtro, U-Net e mistura 0,5. Para cada uma, mostra o texto, o tempo de realce e de transcrição e, se for dada a frase correta (`--referencia`), o WER. Também salva um `.wav` de cada versão, para ouvir, e os espectrogramas lado a lado na mesma escala de cor.

```
.venv/bin/python demo.py --gravar 6 --ruido babble --snr 5 --referencia "frase dita"
.venv/bin/python demo.py fala.wav --ruido branco --snr 0
```

Exemplo medido (fala do `laps_dev` de 4,1 s, babble a 0 dB): 5,6 s no total, incluindo carregar os modelos; U-Net 0,07 s e Whisper cerca de 0,6 s por versão. Numa única fala, o resultado varia: neste exemplo, a mistura (70%) ficou entre sem filtro (60%) e U-Net (80%). O efeito médio só aparece no conjunto de 500 falas (seção 6.3), o que deve ser dito na demonstração. Outros scripts: `gravar.py` e `transcrever.py` (transcrição local sem realce).

**Teste com voz real.** O autor gravou no celular a frase “Aquele que deslocou a montanha é o que começou a remover as pequenas pedras.” em silêncio e com ventilador e vozes de um monitor ao fundo (o `demo.py` lê direto os arquivos .m4a e .mp4 do celular). Com babble a 5 dB somado à gravação em silêncio, a U-Net teve o melhor STOI (0,85, contra 0,74 sem filtro e 0,80 da mistura) e o pior WER (29%, contra 7% nas outras duas versões). Com o ruído real, o WER foi 43% sem filtro, de 79% a 93% com a U-Net (em 3 execuções; o Whisper repetiu uma frase que não foi dita) e 21% com a mistura. Só com o ventilador, o Whisper errou no máximo uma palavra, igual nas três versões. É uma fala só, mas repete o padrão da seção 6.3 com uma voz e um ruído que não estão nos dados.


## 9. Limitações

1. **Fala lida** (LapsBM): benchmarks de leitura superestimam o desempenho em conversa (MAHESHWARI et al., 2025).
2. **Ruído sintético.** O babble é montado com falas do próprio corpus, mais fácil que fala sobreposta real. Não houve teste sistemático com ruído real (só o exemplo com a voz do autor, seção 8).
3. **Poucos locutores:** 35 no LapsBM e 8 no treino da U-Net.
4. **Contaminação parcial do treino da U-Net:** ela foi treinada com todas as frases do CETUC, inclusive as 665 que também aparecem no LapsBM. Como é uma máscara sem modelo de linguagem, o efeito esperado é pequeno, mas não foi medido.
5. **Uma semente de treino**, sem barras de erro entre treinos, por causa do custo em CPU.
6. **Um único reconhecedor** (Whisper `small`). Os dados de treino do Whisper não são públicos e o LapsBM está disponível na internet, então não se pode excluir que o Whisper o tenha visto. Isso afetaria igualmente todas as técnicas, inclusive "sem filtro", e não invalida a comparação entre elas.
7. **Sem correção para comparações múltiplas.**
8. **A fase original é reaproveitada**, o que limita qualquer método que só edite a magnitude.


## 10. Conclusão

Nas condições testadas, nenhum pré-processamento usado sozinho (EDPs, Wiener ou U-Net) reduziu o erro do Whisper com ruído, embora a U-Net tenha melhorado bastante a qualidade do sinal. Pelo contrário: quanto mais forte o realce, maior a piora (U-Net com babble a 0 dB: 54,8% → 70,7% no `laps_test`). Misturar o áudio realçado com o original, porém, deu ganhos pequenos e estatisticamente claros em todas as condições de branco e babble a 10 dB ou menos (babble a 0 dB: 54,8% → 50,5%), confirmados num conjunto de teste aberto uma única vez. O critério inicial (−10% de WER relativo) foi atingido só em parte: com ruído branco a 5 e 0 dB. A lição central se mantém: métricas de sinal não substituem a medida no próprio reconhecedor. Se o pré-processamento for usado, ele deve preservar o sinal original em vez de substituí-lo.


## 11. Trabalhos futuros

1. **Ajuste fino do Whisper com LoRA e ruído**, com controle treinado só em áudio limpo e avaliação no limpo antes e depois, para medir o esquecimento (LIU; QU, 2024; NIU et al., 2024; KWOK; YIP; CHNG, 2024).
2. **Ruído real e fala espontânea.**
3. **Ruído de tipos não vistos** em maior variedade.
4. **Filtros adaptativos ao SNR estimado**, que não processem quando o ruído é fraco (a 20 dB, nenhum realce puro melhorou o STOI no laps_test, e a U-Net baixou o SNR para 17 a 18 dB).
5. **Treinar o realce com a perda do reconhecedor**, como o módulo de supressão de distorção de Wang, Zhao e Qian (2025).


## Declaração de uso de inteligência artificial

Este trabalho contou com o auxílio do assistente de IA Claude (Anthropic) no código, na execução dos experimentos e na redação. As decisões de método, a verificação dos resultados e a responsabilidade pelo conteúdo são do autor.


## Referências

FALABRASIL. **Speech datasets in Brazilian Portuguese**. Disponível em: https://github.com/falabrasil/speech-datasets. Acesso em: 27 nov. 2026.

GOUR, G. B.; UDAYASHANKARA, V.; BADAKH, D. K.; KULKARNI, Y. A. Quest for speech enhancement method in the analysis of pathological voices. **Circuits, Systems, and Signal Processing**, v. 42, p. 3617-3648, 2023. DOI: 10.1007/s00034-022-02286-y.

KWOK, C. Y.; YIP, J. Q.; CHNG, E. S. Low resource language adaptation using two-stage regularization for multilingual ASR. In: INTERNATIONAL CONFERENCE ON ASIAN LANGUAGE PROCESSING (IALP), 2024. p. 332-337. DOI: 10.1109/IALP63756.2024.10661108.

LIU, Y.; QU, D. Parameter-efficient fine-tuning of Whisper for low-resource speech recognition. In: INTERNATIONAL SEMINAR ON ARTIFICIAL INTELLIGENCE, NETWORKING AND INFORMATION TECHNOLOGY (AINIT), 5., 2024. p. 1522-1525. DOI: 10.1109/AINIT61980.2024.10581773.

MAHESHWARI, G.; IVANOV, D.; JOHANNET, T.; EL HADDAD, K. ASR benchmarking: need for a more representative conversational dataset. In: IEEE INTERNATIONAL CONFERENCE ON ACOUSTICS, SPEECH AND SIGNAL PROCESSING (ICASSP), 2025. DOI: 10.1109/ICASSP49660.2025.10888906.

NIU, T.; QU, D.; CHEN, Y.; HU, H. Enhancing large-scale pre-trained models with Mixer for far-field ASR. In: INTERNATIONAL CONFERENCE ON ARTIFICIAL INTELLIGENCE AND COMPUTER ENGINEERING (ICAICE), 5., 2024. p. 972-976. DOI: 10.1109/ICAICE63571.2024.10864289.

O'SHAUGHNESSY, D. Speech enhancement: a review of modern methods. **IEEE Transactions on Human-Machine Systems**, v. 54, n. 1, p. 110-120, jan. 2024. DOI: 10.1109/THMS.2023.3339663.

PERONA, P.; MALIK, J. Scale-space and edge detection using anisotropic diffusion. **IEEE Transactions on Pattern Analysis and Machine Intelligence**, v. 12, n. 7, p. 629-639, 1990.

RADFORD, A.; KIM, J. W.; XU, T.; BROCKMAN, G.; MCLEAVEY, C.; SUTSKEVER, I. Robust speech recognition via large-scale weak supervision. In: INTERNATIONAL CONFERENCE ON MACHINE LEARNING (ICML), 40., 2023. p. 28492-28518.

RIJAL, S.; ADHIKARI, S.; DAHAL, M.; AWALE, M.; OJHA, V. Whisper finetuning on Nepali language. In: INTERNATIONAL CONFERENCE ON ELECTRICAL, COMPUTER, COMMUNICATIONS AND MECHATRONICS ENGINEERING (ICECCME), 5., 2025, Zanzibar. DOI: 10.1109/ICECCME64568.2025.11277459.

RONNEBERGER, O.; FISCHER, P.; BROX, T. U-Net: convolutional networks for biomedical image segmentation. In: MEDICAL IMAGE COMPUTING AND COMPUTER-ASSISTED INTERVENTION (MICCAI), 2015. p. 234-241.

TAAL, C. H.; HENDRIKS, R. C.; HEUSDENS, R.; JENSEN, J. An algorithm for intelligibility prediction of time-frequency weighted noisy speech. **IEEE Transactions on Audio, Speech, and Language Processing**, v. 19, n. 7, p. 2125-2136, 2011. DOI: 10.1109/TASL.2011.2114881.

WANG, W.; ZHAO, S.; QIAN, Y. Advancing non-intrusive suppression on enhancement distortion for noise robust ASR. In: IEEE INTERNATIONAL CONFERENCE ON ACOUSTICS, SPEECH AND SIGNAL PROCESSING (ICASSP), 2025. DOI: 10.1109/ICASSP49660.2025.10889088.

ZHONG, H.; WU, C.; HE, Y. EVAL-ASR: a multi-dimensional evaluation framework for the performance of Chinese speech recognition models. In: INTERNATIONAL CONFERENCE ON ELECTRONIC INFORMATION TECHNOLOGY (EIT), 4., 2025. DOI: 10.1109/EIT67313.2025.11231828.


## Apêndice A. Lições metodológicas

**O erro do DC.** Nos primeiros experimentos, o ruído era escalado pela potência total do sinal, que incluía o DC do LapsBM. O ruído saía muito mais forte que o pedido: com 10 dB pedidos, o SNR real da fala ficava entre −6,5 e +6,1 dB (medição com 12 locutores). O problema apareceu porque o SNR da U-Net ficava preso em ~1,4 dB, qualquer que fosse a entrada. A correção foi remover a média do sinal e do ruído antes de escalar e medir o SNR real de cada mistura. As tabelas de ASR anteriores foram descartadas e refeitas. Lição: conferir o SNR real e desconfiar de métricas que ficam constantes quando deveriam variar.

**O modelo `tiny` alucinava.** Com ruído branco, o Whisper `tiny` deu WER de 99,5% a 10 dB e 118,9% a 0 dB, com texto fluente sem relação com a referência. Um "efeito" do Wiener naquela rodada era artefato da alucinação. Lição: com um reconhecedor fraco demais, o experimento mede o reconhecedor, não o realce.

## Apêndice B. Varredura do PM seletivo

Table: Tabela 8. Varredura do PM seletivo (SNR em dB / STOI médios; 35 locutores, ruído branco).

| Configuração | 10 dB | 5 dB |
|---|---|---|
| margem 8, κ 10 (escolhida) | 11,67 / 0,784 | 6,93 / 0,693 |
| margem 12, κ 10 | 11,82 / 0,773 | 7,17 / 0,679 |
| margem 4, κ 10 | 10,82 / 0,786 | 5,95 / 0,695 |

::: {custom-style="FonteTabela"}
Fonte: o autor (`docs/resultados/pm_seletivo_varredura.csv`).
:::

A margem 8 é a única que fica acima do sinal sem filtro nos dois critérios e nos dois níveis.
