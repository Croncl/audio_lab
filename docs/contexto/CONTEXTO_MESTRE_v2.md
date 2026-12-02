# CONTEXTO MESTRE v2.0: Audio Lab, Ouvir não é entender
Atualizado em 02/12/2026. Substitui a v1.3. Pode mudar conforme o planejamento.
Código e resultados: https://github.com/Croncl/audio_lab (branch `master`).

## 1. Projeto
Disciplina de Aprendizado Profundo. Redução de ruído e reconhecimento de fala (ASR) em pt-BR, só com CPU.
**Pergunta:** reduzir o ruído antes do Whisper diminui o erro de transcrição?
**Conclusão:** melhorar o sinal não implica reconhecer melhor. Realce puro piora o Whisper; misturar 0,5·U-Net + 0,5·original dá ganho pequeno e claro (confirmado no `laps_test`).

## 2. Requisitos e prazos
Problema real, IA efetiva, dados documentados, produto funcional, relatório técnico-científico, apresentação com demonstração.
(Conhecidos só por resumo; o enunciado integral não foi visto.)
**Relatório: 30/11/2026. Apresentação: 04/12/2026.**

## 3. Pronto
- Processamento: STFT 16 kHz (512/128), fase original mantida; Wiener, calor, Perona-Malik e combinações.
- U-Net de máscara treinada no projeto (1.942.289 parâmetros, 30 épocas, CPU).
- ASR com faster-whisper `small` e intervalo de confiança de 95%; scripts de gravação e transcrição (testar antes da demonstração).
- Dados FalaBrasil: LapsBM (35 locutores, 700 falas) e CETUC; nova divisão sem vazamento (`splits_v2.csv`) e ruído determinístico.
- Relatório base: `docs/RELATORIO.md` (tem tabelas antigas marcadas como obsoletas: não reutilizar).
- **Relatório final: `docs/RELATORIO_FINAL.docx`, editado direto no Word pelo autor** (o `.md` é só a versão de partida; `gerar_docx.py` não sobrescreve sem `--forcar`).
- Avaliação final no `laps_test` feita em 28/11 (500 falas, aberto uma vez): `docs/resultados/test_v2/` (`juntar_laps_test.py`).
- Figuras: `docs/figuras/` (`figura_espectrogramas.py`, `figuras_resultados.py`). Demonstração: `demo.py`.
- Ambientes (02/12): a `.venv` da pasta compartilhada é a do Windows; no Linux, `~/.venvs/audio_lab`, com as mesmas versões. `rodar_laps_test.sh` aceita `PY=...`. Os `.wav` dos slides, fora do Git, são recuperados do HTML com `apresentacao/extrair_audios.py`. Estado resumido em `docs/ESTADO_ATUAL.md`.

## 4. Resultados que podem ser citados
**Final, `laps_test` (500 falas, 25 locutores; `docs/resultados/test_v2/resumo_*.csv`), WER %:**

| Condição | Sem filtro | U-Net | Mistura 0,5 |
|---|---|---|---|
| limpo | 6,4 | 6,2 | 6,6 (sem diferença clara) |
| branco 0 dB | 33,1 | 40,9 (piora) | 29,5 (melhora) |
| babble 5 dB | 17,9 | 24,7 (piora) | 16,8 (melhora) |
| babble 0 dB | 54,8 | 70,7 (piora) | 50,5 (melhora) |

- A mistura melhora em todas as condições de branco/babble ≤ 10 dB (IC exclui zero); ganho relativo de 6% a 12%. λ = 0,5 escolhido no `laps_dev` (`docs/resultados/dev_lambda/`).
- Babble 0 dB, remoções: sem filtro 11,9; U-Net 18,1; mistura 9,4.
- Ruído marrom quase não afeta o Whisper (WER 6,2–6,6 mesmo a 0 dB): não serve para avaliar generalização.
- Custo do realce (fator de tempo real): U-Net 0,008; Whisper `small` 0,150.

**Desenvolvimento (reproduzidos em 24/11):**
ASR (`small`, 70 falas): WER 8,5% no limpo; 38,4% (branco, 0 dB); 53,8% (várias vozes, 0 dB).
- Nenhuma técnica reduziu o WER com ruído. U-Net com várias vozes a 0 dB: 53,8% -> 70,1% (+16,3 pontos).
- No limpo, U-Net: 8,5% -> 7,4%, com intervalo quase tocando zero (indício, não prova).

Qualidade (35 locutores, ruído branco), SNR em dB / STOI:

| Entrada | Sem filtro | Wiener+PM seletivo | U-Net |
|---|---|---|---|
| 0 dB | 0,0 / 0,572 | 8,7 / 0,612 | 10,4 / 0,704 |
| 10 dB | 10,0 / 0,771 | 15,8 / 0,790 | 14,5 / 0,817 |

A 20 dB, processar piorou (U-Net 17,3 / 0,895; sem filtro 20,0 / 0,910).

## 5. Limitações a declarar
- Fala lida; ruído sintético; poucos locutores; sem teste com ruído real.
- Resultados acima são anteriores à nova divisão (incluem os 35 locutores).
- A U-Net foi treinada com frases que também aparecem no LapsBM.
- Resultados antigos com `tiny`/`base` em ruído têm SNR errado: não usar.

## 6. Escopo
- **Agora:** relatório, demonstração, slides.
- **Em aberto:** rodar o harness do M02 (patch pronto, fora do GitHub; nenhum baseline real) e LoRA no Whisper `tiny`.
- **Recomendação:** tratar os dois como trabalho futuro. Se forem retomados: usar só `laps_dev` para ajuste; `laps_test` uma única vez; medir custo antes de treinar.

## 7. Bibliografia lida (texto OCR; conferir números no PDF antes de citar)
| Nº | Referência curta | Uso |
|---|---|---|
| 054 | Wang, Zhao, Qian, ICASSP 2025 | Central: realce piorou o Whisper (tiny: 35,03 -> 40,91); misturar com o original recuperou (26,24) |
| 091 | O'Shaughnessy, IEEE THMS 2024 | Revisão; realce antes do ASR frequentemente degrada |
| 036 | Gour et al., CSSP 2023 | Wiener como baseline (qualidade, sem ASR) |
| 059 | Maheshwari et al., ICASSP 2025 | Fala lida superestima o desempenho (leitura parcial) |
| 068 | Zhong, Wu, He, EIT 2025 | Reportar robustez e tempo |
| 085 | Liu, Qu, AINIT 2024 | LoRA no Whisper Large-v2: 40,39 -> 21,40 |
| 066 | Niu et al., ICAICE 2024 | LoRA piorou o Whisper small: 46,98 -> 52,65 |
| 080 | Kwok, Yip, Chng, IALP 2024 | Ajuste completo causa esquecimento |
| 100 | Rijal et al., ICECCME 2025 | Ruído branco no treino: ganho modesto, nulo no tiny |
| 055 | Chien, Sun, APSIPA 2024 | Adapter e augmentation adversarial (wav2vec2/HuBERT) |
| — | Taal, Hendriks, Heusdens, Jensen, IEEE TASLP 2011 (DOI 10.1109/TASL.2011.2114881) | Define o STOI (10 kHz, 15 bandas de 1/3 de oitava até ~4,3 kHz, segmentos de 384 ms, β = −15 dB); validado com ouvintes humanos, não com ASR; limitação: não considera limiar absoluto (p. 2135). Lido em 28/11. |

- Referências ABNT: `BIBLIOGRAFIA_E_MATRIZ.md` (há páginas a completar).
- Conferidos no PDF em 28/11: 054 (Tab. III), 085 (Tab. 2-3), 066 (Tab. I), 036 e 091 batem com o relatório. Correções aplicadas no .docx em 28/11 (backup RELATORIO_FINAL.backup_20261128_2230.docx): OA atribuído a Iwamoto et al. 2022 apud 054; +16,3 (dev) com +15,9 (teste); refs. 091 e Taal com DOI; STOI descrito como medida para ouvintes humanos; "marrom não visto" corrigido (resumo, Dados, Resultados): a U-Net treinou com marrom; o λ não usou marrom.
- Os demais artigos da curadoria **não foram lidos**: não apresentar como lidos.
- 097 e 063: fora da seleção (097, no máximo, como trabalho futuro).
- Relevância no relatório: 054, 091, 036, 059 e 068 sustentam o que foi feito; 085, 066, 080, 100 e 055 entram em trabalhos futuros.

## 8. Trabalhos futuros
LoRA com ruído (com controle só em áudio limpo e avaliação no limpo antes/depois); misturar áudio original e filtrado (054); ruído real e fala espontânea; ruído não visto; filtros adaptativos ao SNR.

## 9. Forma de trabalho (obrigatória)
**Execução: sempre na máquina do usuário.** Em chat, sem acesso à máquina, o assistente não executa: entrega o código ou os comandos, o usuário roda e cola só a saída relevante. Quando roda na máquina do usuário, o assistente pode executar scripts e comandos leves diretamente (figuras, conferência de números, teste da demo); pede confirmação antes de qualquer coisa pesada (treino, benchmark longo) e antes de instalar pacotes. (Decidido em 27/11/2026.)

**Economia sem perder qualidade**
- Um chat por entrega; anexar só os arquivos necessários.
- Respostas curtas, sem repetir o contexto nem arquivos inteiros; mostrar só o trecho alterado.
- Uma etapa por vez: comandos prontos para copiar, com o resultado esperado.
- Em erro, colar a mensagem e as últimas linhas, não o log todo.
- Se faltar informação, perguntar antes de supor.
- Sem pesquisa na web nem subagentes, salvo pedido.

**Qualidade**
- Não inventar resultados; separar feito, proposto e hipótese.
- Todo número vem de arquivo do repositório ou de saída colada, com a origem indicada.
- Código novo vem com uma forma simples de conferir.
- Decisão nova: atualizar este arquivo.

## 10. Apresentação final (04/12)
Feita em HTML a partir do modelo do usuário (28/11): `apresentacao/fonte.html` → `apresentacao/gerar_apresentacao.py` → `apresentacao/audio_lab_apresentacao.html` (arquivo único, offline). Só tema claro; cronômetro no canto (T inicia/pausa); notas do apresentador (N); 15 slides.
Revisão 28/11: capa com fluxo animado (ruído → realce → Whisper → texto); glossário em 2 slides após "O problema" (ruídos e SNR com áudios de `apresentacao/gerar_audios_glossario.py`; técnicas e medidas), tecla G vai e volta do glossário; espectrogramas em painéis separados (`figura_espectrogramas.py --paineis` → `docs/figuras/espectrogramas_babble0_paineis/`), 4 por vez, com botão para EDPs/Wiener; resultado principal com linha de referência "sem filtro". Métodos virou diagrama em leque (5 rotas comparadas em paralelo, não etapas em sequência); slide "Ouça": título "Soar mais limpo não é ser mais entendido" e cartão "Original (sem ruído)". Relatório 4.1: figura `docs/figuras/fluxo_rotas.png` (`figura_fluxo.py`) e equações nativas do Word (OMML) substituem o fluxo em texto; inseridas no .docx em 28/11 como Figura 1 (demais figuras renumeradas 2–6).
Observação (feita): na fala da figura de espectrogramas, a mistura teve transcrição vazia; no laps_test babble 0 dB, transcrições vazias foram mistura 6, sem filtro 16, U-Net 21, PM seletivo 20, Wiener+PM 51 (de 500; `resultados_asr/test/babble_0/falas_small.csv`). Em 4 execuções da figura, só Wiener+PM variou (77,8% em 3, 277,8% em 1, com repetição "o que é…"). Hipótese não verificada: temperature fallback do faster-whisper, que não é determinístico.
Conferência (02/12): o `falas_small.csv` original se perdeu. A reexecução do babble 0 dB no Linux deu WER até 1 ponto acima do original, com os mesmos efeitos, e transcrições vazias mistura 5, sem filtro 19, U-Net 28, PM seletivo 24, Wiener+PM 42. A ordem citada no slide se mantém, então o slide continua com os números originais (6/16/21). Detalhes em `docs/ESTADO_ATUAL.md`.
**O assistente entrega:**
1. Conteúdo slide a slide.
2. Um prompt completo, com todas as informações, para gerar a apresentação a partir do modelo.
3. Scripts para o usuário gerar as imagens na máquina dele.

**Visualizações previstas:** espectrogramas (limpo, com ruído e após cada filtro, na mesma escala); WER por condição de ruído; qualidade do sinal (SNR/STOI) comparada ao WER; diagrama do fluxo; exemplos de transcrição.
Usar só dados que existem; não usar falas de `laps_test` em escolhas ou ajustes.
Slide 14 (02/12), "Demonstração com a minha voz": gravação do autor no celular (WhatsApp, .mp4), com ventilador e vozes do monitor ao fundo. Na frase "Aquele que deslocou a montanha é o que começou a remover as pequenas pedras.", o WER foi 43% sem filtro, 93% com a U-Net (79% em outras 2 execuções; o Whisper repete "O que é que isso?") e 21% com a mistura; em silêncio, 0%. Originais em `meus_audios/voz_ventilador/` (fora do Git); áudios do slide em `apresentacao/audios/voz/`; figura `docs/figuras/demo_voz_ruido_real.png` (`apresentacao/figura_demo_voz.py`, 4 painéis). É uma fala só, ilustrativa, não entra no relatório como resultado.
Slide 13 (02/12): a mesma voz, gravada em silêncio, com babble a 5 dB somado pelo `demo.py` (referência alinhada, então o STOI vale): STOI/WER sem filtro 0,74/7%, U-Net 0,85/29%, mistura 0,80/7% (2 execuções, iguais). No ruído real do slide 14 o STOI não se aplica: a gravação em silêncio é outra tomada, sem alinhamento. Slide 15: LoRA explicado como "fine-tuning só de partes pequenas do modelo"; mistura adaptativa = λ escolhido pelo nível de ruído estimado (o `laps_dev` não mostra direção clara).
