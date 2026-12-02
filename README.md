# Ouvir não é entender: redução de ruído antes do reconhecimento de fala em português, só com CPU

Projeto final de Aprendizado Profundo. Pergunta: **limpar o áudio antes de transcrever faz o Whisper errar menos?**

Foram comparadas, em português brasileiro e só com CPU, quatro famílias de pré-processamento antes do Whisper `small` (faster-whisper):

- EDPs de difusão no espectrograma (calor e Perona-Malik);
- filtro de Wiener;
- uma U-Net de máscara treinada no projeto (1,9 M de parâmetros);
- a mistura do áudio da U-Net com o original.

Relatório completo: [`docs/RELATORIO_FINAL.docx`](docs/RELATORIO_FINAL.docx) (fonte em [`docs/RELATORIO_FINAL.md`](docs/RELATORIO_FINAL.md)).
Apresentação: [`apresentacao/audio_lab_apresentacao.html`](apresentacao/audio_lab_apresentacao.html) (arquivo único, abre offline no navegador).
Material de estudo sobre a U-Net (espectrograma, máscara, arquitetura, treino), interativo: [`apresentacao/unet_explicada_v2.html`](apresentacao/unet_explicada_v2.html).

## Principais resultados

Avaliação final no `laps_test`: 500 falas de 25 locutores, aberto uma única vez, com tudo congelado antes. WER (%) do Whisper `small`. Os símbolos ↑ e ↓ indicam piora e melhora em relação a sem filtro, com IC 95% (bootstrap pareado) excluindo zero.

| Condição | Sem filtro | PM seletivo | Wiener + PM sel. | U-Net | Mistura 0,5 |
|---|---|---|---|---|---|
| limpo | 6,4 | 6,4 | 6,6 | 6,2 | 6,6 |
| branco 10 dB | 10,0 | 10,3 | 10,5 | 11,1 ↑ | 9,3 ↓ |
| branco 5 dB | 17,1 | 16,3 | 16,6 | 20,6 ↑ | 15,1 ↓ |
| branco 0 dB | 33,1 | 32,0 | 35,6 ↑ | 40,9 ↑ | 29,5 ↓ |
| babble 10 dB | 9,3 | 9,4 | 10,6 ↑ | 10,6 ↑ | 8,7 ↓ |
| babble 5 dB | 17,9 | 18,8 ↑ | 21,6 ↑ | 24,7 ↑ | 16,8 ↓ |
| babble 0 dB | 54,8 | 56,0 | 64,3 ↑ | 70,7 ↑ | 50,5 ↓ |

Fonte: [`docs/resultados/test_v2/`](docs/resultados/test_v2/). O ruído marrom e as condições a 20 dB estão no relatório.

- **Realce puro não ajuda o Whisper.** A U-Net é a melhor técnica em qualidade do sinal (SNR e STOI), mas é a que mais piora o WER: +15,9 pontos com babble a 0 dB. EDP e Wiener também não reduzem o WER de forma útil.
- **A mistura ajuda pouco, mas de forma consistente.** Somar metade do áudio da U-Net com metade do original (λ = 0,5, escolhido no `laps_dev`) reduziu o WER em todas as condições de branco e babble a 10 dB ou menos. A redução relativa foi de 6% a 12%.
- **O mecanismo são as remoções.** A máscara apaga trechos de fala. Com babble a 0 dB, as palavras perdidas sobem de 11,9% para 18,1% com a U-Net, e a mistura as reduz para 9,4%.
- **Lição:** SNR e STOI medem o que o ouvido humano percebe, não o que o reconhecedor precisa. O realce precisa ser avaliado no próprio reconhecedor.

![Ganho de STOI contra variação do WER](docs/figuras/qualidade_vs_wer.png)

**Custo em CPU** (fator de tempo real): U-Net 0,008; Whisper `small` 0,15. O realce custa pouco perto da transcrição.

## Dados e protocolo

São duas bases públicas da FalaBrasil (licença MIT), com papéis separados:

| Base | Papel | Uso |
|---|---|---|
| **CETUC** | treino da U-Net | 8 locutores (11,3 h) para treino; 3 outros (4,6 h) para validação |
| **LapsBM** | avaliação com o Whisper | `laps_dev`: 10 locutores, 200 falas, para escolhas (λ); `laps_test`: 25 locutores, 500 falas, aberto uma vez |

- `laps_dev` e `laps_test` não têm locutores nem frases em comum ([`data/manifests/splits_v2.csv`](data/manifests/splits_v2.csv), gerado por `gerar_splits.py`).
- **Ruído:** branco, babble (6 falas somadas) e marrom, gerado de forma determinística, com o SNR real conferido em cada mistura (`ruido_det.py`).
- Protocolo completo em [`docs/PROTOCOLO_EXPERIMENTAL.md`](docs/PROTOCOLO_EXPERIMENTAL.md).

Os papéis `lora_train` e `lora_dev` do `splits_v2.csv` foram preparados para o ajuste fino do Whisper com LoRA, que ficou como trabalho futuro e não foi executado.

## Limitações

- O LapsBM é fala lida, e o ruído é sintético.
- Há um único reconhecedor (Whisper `small`) e uma única semente de treino.
- Não há correção para comparações múltiplas.
- A U-Net foi treinada com frases do CETUC que também aparecem no LapsBM.

Lista completa na seção 9 do relatório.

## Estrutura

```
demo.py                 demonstração: grava ou carrega uma fala, adiciona ruído e compara sem filtro, U-Net e mistura
benchmark_asr.py        WER/CER/S-D-I do Whisper por técnica, ruído e SNR, com IC 95% pareado
ruido_det.py            ruído determinístico com SNR exato
edp_lab.py              STFT, EDPs, Wiener, máscaras e métricas de sinal
treino/                 U-Net: dados.py, modelo.py, treinar.py, avaliar.py (qualidade do sinal)
modelos/unet_v1/best.pt modelo treinado (época 25)
gerar_splits.py         divisões sem vazamento (data/manifests/splits_v2.csv)
preparar_dados.py       baixa LapsBM/CETUC, converte para 16 kHz e gera manifestos
rodar_laps_test.sh      avaliação final no laps_test (uma condição por processo, retomável)
juntar_laps_test.py     junta as condições em docs/resultados/test_v2/
figuras_resultados.py, figura_espectrogramas.py, figura_fluxo.py   figuras do relatório e dos slides
gerar_docx.py           gera docs/RELATORIO_FINAL.docx a partir do .md (pandoc)
apresentacao/           slides em HTML (fonte.html -> gerar_apresentacao.py; extrair_audios.py recupera os .wav);
                        unet_explicada_v2.html: material de estudo sobre a U-Net
docs/                   relatório, protocolo, bibliografia, resultados (CSVs e gráficos) e figuras
textutil.py             normalização de texto e WER
run_lab.py, edp_stft_passo_a_passo.ipynb   laboratório inicial de EDPs em espectrogramas
transcrever.py, gravar.py                  transcrição e gravação simples
```

`data/`, `outputs*/`, `resultados_*/`, `meus_audios*/`, `mlflow.db` e `mlartifacts/` são gerados localmente e não ficam no Git.

## Instalação

```bash
python3 -m venv .venv && source .venv/bin/activate     # Windows: py -m venv .venv; .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

O `faster-whisper` baixa os pesos do modelo na primeira execução; depois roda offline. Tudo roda em CPU. Se houver GPU NVIDIA com CUDA, ela é usada automaticamente. GPU AMD não é aproveitada.

**Pasta compartilhada entre Windows e Linux.** Se a pasta do projeto estiver num disco usado pelos dois sistemas, a `.venv` só serve para um deles. Crie o ambiente do outro sistema fora do projeto, por exemplo em `~/.venvs/audio_lab`, e chame o Python dele direto. O `rodar_laps_test.sh` aceita o caminho pela variável `PY`:

```bash
PY=~/.venvs/audio_lab/bin/python bash rodar_laps_test.sh
```

Versões dos ambientes atuais, iguais no Windows e no Linux, com Python 3.14: torch 2.14.1 (só CPU), faster-whisper 1.2.1, ctranslate2 4.8.3, numpy 2.5.4, scipy 1.18.1, librosa 1.0.0, pandas 3.1.0, pystoi 0.4.1, Pillow 13.0.0. Com elas a apresentação é remontada idêntica, byte a byte, à versão do Git.

## Como reproduzir

```bash
# 1. Dados e divisões
python preparar_dados.py --dataset lapsbm
python preparar_dados.py --dataset cetuc --splits train --max-locutores 8
python preparar_dados.py --dataset cetuc --splits dev --max-locutores 3
python gerar_splits.py

# 2. Treino da U-Net (~9 min por época em CPU; 30 épocas)
python treino/treinar.py --teste-rapido          # só para ver se roda
python treino/treinar.py --nome unet_v1 --epocas 30

# 3. Escolha do λ no laps_dev (exemplo: babble)
python benchmark_asr.py --papel laps_dev --por-locutor 0 --modelo small --ruido babble --snrs 10 5 0 \
    --frentes nenhum unet mistura --lambdas 0.3 0.5 0.7 --saida resultados_asr/dev/babble

# 4. Avaliação final no laps_test (uma única vez) e tabelas
bash rodar_laps_test.sh
python juntar_laps_test.py
python figuras_resultados.py

# 5. Relatório e apresentação
python gerar_docx.py                              # recusa sobrescrever um .docx existente (--forcar)
python apresentacao/extrair_audios.py            # recupera os .wav dos slides a partir do HTML do Git
python apresentacao/gerar_apresentacao.py
```

Os `.wav` da apresentação não vão para o Git (`*.wav` está no `.gitignore`), mas ficam embutidos no HTML final. Por isso o `extrair_audios.py` os recupera sem precisar rodar nada de novo. Os do glossário também podem ser regerados com `apresentacao/gerar_audios_glossario.py`.

### Demonstração

```bash
python demo.py --gravar 6 --ruido babble --snr 5 --referencia "frase que eu disser"
python demo.py minha_fala.wav --ruido branco --snr 0
```

A demonstração mostra o texto, o WER, os áudios e os espectrogramas de cada versão. Numa fala só, o resultado varia bastante. O efeito médio só aparece no conjunto de 500 falas.

O arquivo pode vir direto do celular (`.m4a` ou `.mp4`, como os áudios do WhatsApp).

### Teste com voz real

A mesma frase foi gravada no celular pelo autor em silêncio e com ruído real (ventilador e vozes de um monitor ao fundo). Frase: *"Aquele que deslocou a montanha é o que começou a remover as pequenas pedras."* (14 palavras).

| Caso | Ruído | Sem filtro | U-Net | Mistura 0,5 |
|---|---|---|---|---|
| Gravação em silêncio | nenhum | WER 0% | 0% | 0% |
| Gravação em silêncio | babble 5 dB somado pelo `demo.py` | WER 7% · STOI 0,74 | **WER 29%** · **STOI 0,85** | WER 7% · STOI 0,80 |
| Gravação com ruído real | ventilador + vozes do monitor | WER 43% | WER 79–93% | **WER 21%** |

- **Babble somado:** a U-Net tem o melhor STOI e o pior WER. É o resultado principal do trabalho, reproduzido numa voz nova.
- **Ruído real:** a U-Net apaga trechos de fala e o Whisper passa a repetir uma frase que não foi dita ("O que é que isso?"). A mistura reduz o erro pela metade em relação a sem filtro.
- Em 3 execuções, sem filtro e mistura deram sempre o mesmo WER; a U-Net variou entre 79% e 93% no ruído real.
- No ruído real o STOI não se aplica: ele exige a mesma gravação sem ruído, alinhada, e a gravação em silêncio é outra tomada.
- Só com ventilador (SNR estimado de 11 a 19 dB), o Whisper errou no máximo 1 palavra, e as três versões ficaram iguais.
- É uma fala só: ilustra o resultado médio das 500 falas, não o substitui. Slides 13 e 14 da apresentação; figura em [`docs/figuras/demo_voz_ruido_real.png`](docs/figuras/demo_voz_ruido_real.png).

## Referências principais

- Wang, Zhao e Qian (ICASSP 2025): o realce antes do Whisper piora o WER, e somar o áudio original recupera o desempenho.
- O'Shaughnessy (IEEE THMS 2024): revisão de métodos de realce de fala.
- Perona e Malik (1990): difusão anisotrópica.
- Ronneberger, Fischer e Brox (2015): U-Net.
- Taal et al. (2011): STOI.
- Radford et al. (2023): Whisper.
- FalaBrasil, *Speech datasets in Brazilian Portuguese*: https://github.com/falabrasil/speech-datasets

Referências completas no relatório.

## Nota: duas definições de LSD

- `edp_lab.lsd_db` (usada em `run_lab.py`): STFT do librosa, n_fft 512, hop 128, piso de −80 dB.
- `treino/avaliar.py`: STFT do scipy (`nperseg=512`, `noverlap=384`), sem piso, log com epsilon 1e-5.

Os valores não são comparáveis entre os dois scripts.
