"""
registro_experimento.py: registro mínimo, sem MLflow.

    from registro_experimento import Experimento
    e = Experimento("m03_lora_pilot", {"lr": 1e-3, "semente": 0})
    e.metricas({"wer": 12.3, "condicao": "branco_10"})
    e.metricas({"wer": 15.1, "condicao": "babble_0"})

Cria experiments/results/<id>/ com config.json, env.json (versões, CPU, RAM, SO) e metricas.csv
(uma linha por chamada de metricas(); colunas = união das chaves).
"""
import csv
import json
import os
import platform
import subprocess
import sys
import time
from importlib import metadata
from pathlib import Path

PACOTES = ("numpy", "scipy", "librosa", "soundfile", "pandas", "pystoi", "torch", "transformers", "peft",
           "faster-whisper", "ctranslate2")


def _ram_gb():
    try:
        for l in open("/proc/meminfo"):
            if l.startswith("MemTotal"):
                return round(int(l.split()[1]) / 1024 ** 2, 1)
    except OSError:
        pass
    return None


def _cpu():
    try:
        for l in open("/proc/cpuinfo"):
            if l.startswith("model name"):
                return l.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


def ambiente():
    versoes = {}
    for p in PACOTES:
        try:
            versoes[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            pass
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except OSError:
        commit = ""
    return dict(python=sys.version.split()[0], so=platform.platform(), cpu=_cpu(), nucleos=os.cpu_count(),
                ram_gb=_ram_gb(), pacotes=versoes, commit=commit or None,
                data=time.strftime("%Y-%m-%d %H:%M:%S"))


class Experimento:
    def __init__(self, id_exp, config, raiz="experiments/results"):
        self.pasta = Path(raiz) / id_exp
        self.pasta.mkdir(parents=True, exist_ok=True)
        (self.pasta / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        (self.pasta / "env.json").write_text(json.dumps(ambiente(), indent=2, ensure_ascii=False), encoding="utf-8")
        self.linhas = []

    def metricas(self, d):
        self.linhas.append(dict(d))
        cols = list(dict.fromkeys(k for l in self.linhas for k in l))
        with open(self.pasta / "metricas.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(self.linhas)
