"""
gerar_splits.py: M01. Gera data/manifests/splits_v2.csv (id, dataset, speaker, papel, semente) e testa vazamento.

    python gerar_splits.py

Papéis:
  lora_train  CETUC, locutores de `train`, só frases que NÃO estão no LapsBM, 80% das frases
  lora_dev    CETUC, locutores de `dev`,   só frases que NÃO estão no LapsBM, 20% das frases
  laps_dev    LapsBM, 10 locutores (3 F + 7 M, proporcional ao 10 F / 25 M do corpus)
  laps_test   LapsBM, 25 locutores. BLOQUEADO até o M05 (usar uma vez).
Falas do CETUC fora dos papéis (frase do LapsBM, ou locutor x frase do outro lado) ficam sem papel e não entram.
"""
import argparse
import random
from pathlib import Path

import pandas as pd

SEMENTE = 0
N_LAPS_DEV_F, N_LAPS_DEV_M = 3, 7
FRAC_FRASES_TREINO = 0.8


def sexo(spk):
    return spk.rsplit("_", 1)[-1][0] if "_" in spk else spk.split("-")[-1][0]


def gerar(cetuc, laps, semente=SEMENTE):
    rng = random.Random(semente)
    frases_laps = set(laps.texto_norm)
    candidatas = sorted(set(cetuc.texto_norm) - frases_laps)
    rng.shuffle(candidatas)
    k = round(FRAC_FRASES_TREINO * len(candidatas))
    f_train, f_dev = set(candidatas[:k]), set(candidatas[k:])

    c = cetuc.copy()
    c["papel"] = ""
    c.loc[(c.split == "train") & c.texto_norm.isin(f_train), "papel"] = "lora_train"
    c.loc[(c.split == "dev") & c.texto_norm.isin(f_dev), "papel"] = "lora_dev"

    spks = sorted(laps.speaker.unique())
    fem = [s for s in spks if sexo(s) == "F"]
    mas = [s for s in spks if sexo(s) == "M"]
    dev = set(rng.sample(fem, N_LAPS_DEV_F) + rng.sample(mas, N_LAPS_DEV_M))
    l = laps.copy()
    l["papel"] = l.speaker.map(lambda s: "laps_dev" if s in dev else "laps_test")

    out = pd.concat([c[c.papel != ""], l])[["id", "dataset", "speaker", "papel"]].copy()
    out["semente"] = semente
    return out.reset_index(drop=True), dict(candidatas=len(candidatas), f_train=f_train, f_dev=f_dev, dev=sorted(dev))


def testar(out, cetuc, laps, info):
    txt = dict(zip(pd.concat([cetuc, laps]).id, pd.concat([cetuc, laps]).texto_norm))
    out = out.assign(texto=out.id.map(txt))
    g = {p: d for p, d in out.groupby("papel")}
    t, d = g["lora_train"], g["lora_dev"]
    assert not set(t.texto) & set(d.texto), "frase em lora_train e lora_dev"
    assert not set(t.speaker) & set(d.speaker), "locutor em lora_train e lora_dev"
    assert not set(g["laps_dev"].speaker) & set(g["laps_test"].speaker), "locutor em laps_dev e laps_test"
    assert g["laps_dev"].speaker.nunique() == 10 and g["laps_test"].speaker.nunique() == 25
    laps_txt = set(laps.texto_norm)
    assert not set(t.texto) & laps_txt and not set(d.texto) & laps_txt, "frase do LapsBM no CETUC lora_*"
    assert out.id.is_unique
    print("TESTES OK: sem interseção de frase/locutor; 10 + 25 = 35; nenhuma frase do LapsBM em lora_*")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cetuc", default="data/manifests/cetuc.csv")
    ap.add_argument("--lapsbm", default="data/manifests/lapsbm.csv")
    ap.add_argument("--saida", default="data/manifests/splits_v2.csv")
    ap.add_argument("--semente", type=int, default=SEMENTE)
    a = ap.parse_args()
    cetuc, laps = pd.read_csv(a.cetuc), pd.read_csv(a.lapsbm)
    out, info = gerar(cetuc, laps, a.semente)
    testar(out, cetuc, laps, info)
    Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(a.saida, index=False)
    dur = dict(zip(pd.concat([cetuc, laps]).id, pd.concat([cetuc, laps]).dur_s))
    out["h"] = out.id.map(dur) / 3600
    print(f"frases CETUC fora do LapsBM: {info['candidatas']} (treino {len(info['f_train'])}, dev {len(info['f_dev'])})")
    print(out.groupby("papel").agg(falas=("id", "count"), locutores=("speaker", "nunique"), horas=("h", "sum")).round(2).to_string())
    print("laps_dev:", info["dev"])
    print(f"salvo em {a.saida}")


if __name__ == "__main__":
    main()
