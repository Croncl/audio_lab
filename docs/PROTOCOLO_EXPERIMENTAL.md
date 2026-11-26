# Protocolo experimental (M01, 26/11/2026)

Vale para todos os experimentos novos (LoRA e comparações). Os resultados do M00 e anteriores (35 locutores do LapsBM, `unet_v1` treinada em 11,3 h do CETUC) ficam como **histórico**: não foram obtidos com esta divisão.

## 1. Achados que motivam a divisão
- **Vazamento de frases treino→dev no CETUC: 100%.** Cada locutor lê as mesmas ~1000 frases (997 distintas, iguais em `train` e `dev`). A divisão por locutor não basta; é preciso dividir por frase.
- **Sobreposição CETUC–LapsBM: 665 das 700 frases do LapsBM (95%) existem no CETUC.** Para modelos com decoder de linguagem (Whisper), treinar com essas frases contaminaria o teste. Só entram no fine-tuning as **332 frases do CETUC que não estão no LapsBM**.
- A `unet_v1` foi treinada com todas as frases do CETUC, inclusive as 665 em comum. É uma máscara sobre o espectrograma, sem modelo de linguagem; o efeito esperado é pequeno, mas a limitação fica declarada.
- Frases de locutores diferentes do LapsBM são todas distintas (700 frases distintas): `laps_dev` e `laps_test` são disjuntos também por frase.

## 2. Divisões (`data/manifests/splits_v2.csv`, semente 0, gerado por `gerar_splits.py`)

| Papel | Origem | Locutores | Falas | Horas | Regra |
|---|---|---|---|---|---|
| `lora_train` | CETUC `train` | 8 | 2128 | 2,99 | frases fora do LapsBM, 266 frases (80%) |
| `lora_dev` | CETUC `dev` | 3 | 198 | 0,30 | frases fora do LapsBM, 66 frases (20%), disjuntas do treino |
| `laps_dev` | LapsBM | 10 (3 F + 7 M) | 200 | 0,24 | seleção e ajuste de hiperparâmetros |
| `laps_test` | LapsBM | 25 | 500 | 0,66 | **bloqueado até o M05; usado uma vez** |

- Locutores `lora_train` (CETUC): AnaVarela_F042, IvanMariano_M008, JonatasPortugal_M031, Madel_F002, MarcosBittencourt_M006, Mariana_F024, Paulinho_M000, Pedro_M028.
- Locutores `lora_dev` (CETUC): CarolinaMagalhaes_F050, LuizCarlos_M029, SallesAbi-Abib_M047.
- `laps_dev`: LapsBM-F015, F026, F035, M002, M022, M023, M028, M029, M030, M032 (proporcional ao corpus: 10 F e 25 M). `laps_test` são os outros 25.
- Os 8 + 3 locutores do CETUC têm as mesmas contagens do treino da U-Net (8 e 3); a lista exata usada naquele treino não foi registrada na época, então a coincidência não foi verificada.
- Testes automáticos (`gerar_splits.py`): zero interseção de frase e de locutor entre `lora_train` e `lora_dev`; zero interseção de locutor entre `laps_dev` e `laps_test` (10 + 25 = 35); nenhuma frase do LapsBM em `lora_*`.

## 3. Regras de uso
1. Treino: só `lora_train`. Seleção de modelo, de época e de hiperparâmetros: só `lora_dev` e `laps_dev`.
2. `laps_test` é aberto **uma única vez**, no M05, com a configuração final já congelada.
3. Nenhuma decisão é tomada olhando `laps_test`. Os números do M00 (35 locutores) incluem esses locutores e não servem como resultado final.

## 4. Ruído (`ruido_det.py`)
- Treino do LoRA: **branco, rosa, babble**; SNR uniforme em [−5, 20] dB.
- Teste não visto: **marrom** (1/f²). Gravações reais, se houver tempo (declarar se ficar de fora).
- Avaliação: SNR ∈ {limpo, 20, 10, 5, 0} dB, em todos os tipos.
- Determinismo: semente = `zlib.crc32("id|tipo|snr")`; mesma tripla → mesmo ruído, também entre processos (testado por sha256).
- DC removido do sinal e do ruído antes de escalar. O SNR real é medido em cada mistura e o código falha se desviar mais de 0,05 dB (testado em 100 misturas: desvio máximo 0,0000 dB).
- Babble: soma de 6 trechos de outros locutores do mesmo papel (treino: de `lora_train`; avaliação: de `laps_dev` ou `laps_test`), pool em ordem estável por id. É babble montado, mais fácil que fala sobreposta real.

## 5. Métricas
WER, CER, e a decomposição S/D/I (substituições, remoções, inserções) com a normalização de `textutil.py` aplicada aos dois lados; SNR, STOI e LSD para os experimentos de realce; tempo, fator de tempo real, RAM de pico e número de parâmetros (treináveis e totais) para o custo em CPU.
- **LSD:** usar a definição de `treino/avaliar.py` (scipy, `nperseg=512`, `noverlap=384`, log com epsilon 1e-5). Não misturar com `edp_lab.lsd_db` (nota no README).
- As referências do FalaBrasil têm erros de digitação; o WER nunca chega a 0.

## 6. Estatística
- IC 95% por **bootstrap pareado**, 2000 reamostras **por fala** (mesmas falas, mesmo ruído em todas as condições comparadas).
- Efeito classificado como MELHORA/PIORA só se o IC da diferença não incluir 0.
- **Número de comparações:** cada tabela informa quantas comparações contém. Não há correção para comparações múltiplas; um efeito isolado com IC encostando em 0 é indício, não resultado (como o "MELHORA" da U-Net em limpo, no relatório).
- **Sementes de treino: 1.** O custo em CPU (~6 h no total) não permite repetir. Sem barras de erro entre treinos; declarado como limitação.

## 7. Registro
`registro_experimento.py` grava `experiments/results/<id>/` com `config.json`, `env.json` (versões, CPU, RAM, SO, commit) e `metricas.csv`.

## 8. Limitações conhecidas
- Poucas falas por papel: `laps_dev` tem 200 falas (10 locutores); `lora_train` tem ~3 h (266 frases, 8 locutores).
- Fala lida (benchmarks de leitura superestimam o desempenho real; verificar no PDF da referência 059).
- Ruído sintético; o LapsBM tem ruído de gravação próprio e DC grande.
- A varredura de margem e κ do PM seletivo (M00) usou os 35 locutores; fica como histórico.
