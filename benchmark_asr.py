"""
benchmark_asr.py — O realce de áudio melhora a transcrição do faster-whisper?

Para cada fala do manifesto (por padrão, LapsBM/test) e para cada condição de ruído
(limpo, e ruído branco a SNR 20/10/5/0 dB), aplica cada "frente" de realce e transcreve.
Mede o WER (%) com normalização de texto e compara cada frente contra "nenhum" com
intervalo de confiança de 95% por bootstrap (pareado: mesmas falas, mesmo ruído).

    python benchmark_asr.py                              # tiny, 3 falas por locutor (~105 falas)
    python benchmark_asr.py --modelo base --por-locutor 20
    python benchmark_asr.py --frentes nenhum wiener --snrs 10 0

Atenção: o LapsBM foi gravado em ambiente não controlado, então o "limpo" já tem ruído real.
Saídas em resultados_asr/: falas_<modelo>.csv (uma linha por fala×condição×frente),
resumo_<modelo>.csv e wer_<modelo>.png.
"""
import argparse
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf

import edp_lab as L
import ruido_det
from textutil import normalizar_texto

FRENTES = ["nenhum", "perona_malik", "wiener", "wiener+pm", "pm_seletivo", "wiener+pm_sel", "unet", "unet+pm_sel"]
KAPPA, DT, N_ITER, N_ITER_SEL = 10.0, 0.2, 3, 10
CFG = {"tipo": "branco", "pool": [], "det": False}   # pool: (locutor, audio) p/ babble; det: ruido_det (protocolo v2)


def lambda_mistura(frente):
    """'mistura@0.5' -> 0.5 (peso do áudio realçado pela U-Net; 1 - λ fica com o original)."""
    return float(frente.split("@", 1)[1]) if frente.startswith("mistura@") else None


# ----------------------------------------------------------------------
def aplicar_frente(y, frente, cache=None):
    """Aplica uma técnica de realce e devolve o áudio com o MESMO volume (RMS) da entrada.
    `cache` (dict) guarda a saída da U-Net para reaproveitar entre 'unet' e 'mistura@λ' da mesma fala."""
    if frente == "nenhum":
        return y
    lam = lambda_mistura(frente)
    if lam is not None or frente == "unet":
        if cache is None or "unet" not in cache:
            from modelo import realcar
            yu = realcar(CFG["unet"], y)
            if cache is not None:
                cache["unet"] = yu
        yu = cache["unet"] if cache is not None else yu
        if frente == "unet":
            return L.igualar_nivel(y, yu)
        # OA ("observation adding", Wang, Zhao e Qian, ICASSP 2025): λ·realçado + (1-λ)·original
        return L.igualar_nivel(y, lam * yu + (1 - lam) * (y - y.mean()))
    if frente == "perona_malik":
        r = L.aplicar_edp(y, "perona_malik", kappa=KAPPA, dt=DT, n_iter=N_ITER)
    elif frente == "wiener":
        r = L.aplicar_edp(y, None, pre="wiener")
    elif frente == "wiener+pm":
        r = L.aplicar_edp(y, "perona_malik", pre="wiener", kappa=KAPPA, dt=DT, n_iter=N_ITER)
    elif frente == "pm_seletivo":
        r = L.aplicar_edp(y, "perona_malik", seletivo=True, kappa=KAPPA, dt=DT, n_iter=N_ITER_SEL)
    elif frente in ("unet", "unet+pm_sel"):
        from modelo import realcar
        yu = realcar(CFG["unet"], y)
        if frente == "unet":
            r = {"y_out": yu}
        else:
            r = L.aplicar_edp(yu, "perona_malik", seletivo=True, kappa=KAPPA, dt=DT, n_iter=N_ITER_SEL)
    elif frente == "wiener+pm_sel":
        r = L.aplicar_edp(y, "perona_malik", pre="wiener", seletivo=True, kappa=KAPPA, dt=DT, n_iter=N_ITER_SEL)
    else:
        raise ValueError(f"frente desconhecida: {frente}")
    return L.igualar_nivel(y, r["y_out"])


def dist_edicao(a, b):
    """Distância de Levenshtein entre duas listas (palavras)."""
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, yv in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != yv)))
        prev = cur
    return prev[-1]


def contagem_ops(ref, hip):
    """Alinhamento de Levenshtein: (substituições, remoções, inserções). S + D + I = distância."""
    n, m = len(ref), len(hip)
    d = [[(j, 0, 0, j) for j in range(m + 1)]]          # (custo, S, D, I)
    for i in range(1, n + 1):
        lin = [(i, 0, i, 0)]
        for j in range(1, m + 1):
            c, s_, d_, i_ = d[i - 1][j - 1]
            sub = (c + (ref[i - 1] != hip[j - 1]), s_ + (ref[i - 1] != hip[j - 1]), d_, i_)
            c, s_, d_, i_ = d[i - 1][j]
            rem = (c + 1, s_, d_ + 1, i_)
            c, s_, d_, i_ = lin[j - 1]
            ins = (c + 1, s_, d_, i_ + 1)
            lin.append(min(sub, rem, ins))
        d.append(lin)
    return d[n][m][1:]


def escolher_falas(manifesto, split, por_locutor, seed=0, papel=None, splits="data/manifests/splits_v2.csv"):
    """papel (laps_dev | laps_test): falas do splits_v2.csv; por_locutor <= 0 = todas."""
    df = pd.read_csv(manifesto)
    if papel:
        ids = pd.read_csv(splits).query("papel == @papel").id
        df = df[df.id.isin(set(ids))].copy()
        assert len(df) == len(ids), f"{papel}: {len(ids)} ids no splits, {len(df)} no manifesto"
    else:
        df = df[df.split == split].copy()
    df = df[df.texto_norm.fillna("").str.strip() != ""].sort_values("id")
    if por_locutor <= 0:
        return df.reset_index(drop=True)
    rng = np.random.default_rng(seed)
    partes = []
    for _, g in df.groupby("speaker"):
        idx = rng.permutation(len(g))[:por_locutor]
        partes.append(g.iloc[np.sort(idx)])
    return pd.concat(partes).reset_index(drop=True)


def rodar(asr, falas, frentes, snrs, log=print, com_limpo=True):
    """asr: função(audio float32 16 kHz) -> texto. Retorna DataFrame (falas × condição × frente)."""
    condicoes = (["limpo"] if com_limpo else []) + [f"snr{s}" for s in snrs]
    linhas, t_asr = [], 0.0
    t0 = time.perf_counter()
    for ci, cond in enumerate(condicoes):
        for i, f in falas.iterrows():
            y, sr = sf.read(f.wav, dtype="float32")
            y = y - y.mean()   # remove DC
            assert sr == L.SR, f"{f.wav}: esperado {L.SR} Hz, veio {sr}"
            if cond != "limpo":
                pool = [p for sp, p in CFG["pool"] if sp != f.speaker]
                if CFG["det"]:   # protocolo v2: semente por (id, tipo, SNR) e SNR real verificado
                    y, _ = ruido_det.misturar(y, f.id, CFG["tipo"], float(cond[3:]), pool=pool)
                else:
                    y = L.adicionar_ruido_tipo(y, float(cond[3:]), CFG["tipo"], seed=1000 + i, pool=pool)   # mesmo ruído p/ todas as frentes
            cache = {}
            for fr in frentes:
                t1 = time.perf_counter()
                ye = aplicar_frente(y, fr, cache)
                t_fr = time.perf_counter() - t1
                t1 = time.perf_counter()
                hip = normalizar_texto(asr(ye))
                t_w = time.perf_counter() - t1
                t_asr += t_w
                ref = f.texto_norm.split()
                s_, d_, i_ = contagem_ops(ref, hip.split())
                cr, ch = f.texto_norm.replace(" ", ""), hip.replace(" ", "")
                linhas.append(dict(id=f.id, speaker=f.speaker, condicao=cond, frente=fr, ref=f.texto_norm, hip=hip,
                                   erros=s_ + d_ + i_, subs=s_, rems=d_, ins=i_, palavras=len(ref),
                                   erros_car=dist_edicao(list(cr), list(ch)), caracteres=len(cr),
                                   t_realce_s=t_fr, t_asr_s=t_w, dur_s=f.dur_s))
            if (i + 1) % 20 == 0 or i + 1 == len(falas):
                feito = ci * len(falas) + i + 1
                total = len(condicoes) * len(falas)
                dec = time.perf_counter() - t0
                log(f"  [{cond}] fala {i + 1}/{len(falas)} | progresso {100 * feito / total:.0f}% | "
                    f"decorrido {dec / 60:.1f} min | restante ~{dec * (total - feito) / feito / 60:.1f} min")
    df = pd.DataFrame(linhas)
    df.attrs["tempo_asr_s"] = t_asr
    return df


def resumir(df, frentes, boot=2000, seed=0):
    """WER por condição×frente e Δ vs 'nenhum' com IC95% bootstrap (pareado)."""
    rng = np.random.default_rng(seed)
    condicoes = list(dict.fromkeys(df.condicao))
    linhas = []
    for cond in condicoes:
        d = df[df.condicao == cond]
        base = d[d.frente == "nenhum"].sort_values("id") if "nenhum" in frentes else None
        n = d[d.frente == frentes[0]].shape[0]
        idx = rng.integers(0, n, size=(boot, n))
        for fr in frentes:
            g = d[d.frente == fr].sort_values("id")
            e, p = g.erros.to_numpy(), g.palavras.to_numpy()
            wer = 100 * e.sum() / p.sum()
            lo, hi = np.percentile(100 * e[idx].sum(1) / p[idx].sum(1), [2.5, 97.5])
            linha = dict(condicao=cond, frente=fr, falas=len(g), WER=wer, WER_ic_lo=lo, WER_ic_hi=hi)
            if "erros_car" in g:
                linha.update(CER=100 * g.erros_car.sum() / g.caracteres.sum(),
                             S=100 * g.subs.sum() / p.sum(), D=100 * g.rems.sum() / p.sum(), I=100 * g.ins.sum() / p.sum(),
                             fator_realce=g.t_realce_s.sum() / g.dur_s.sum())
            if base is not None and fr != "nenhum":
                eb = base.erros.to_numpy()
                delta = 100 * (e - eb).sum() / p.sum()
                dl, dh = np.percentile(100 * (e[idx] - eb[idx]).sum(1) / p[idx].sum(1), [2.5, 97.5])
                linha.update(delta_vs_nenhum=delta, delta_lo=dl, delta_hi=dh,
                             efeito="MELHORA" if dh < 0 else ("PIORA" if dl > 0 else "sem diferença clara"))
            linhas.append(linha)
    return pd.DataFrame(linhas)


# cores dos gráficos de WER (mesmas de figuras_resultados.py; paleta validada para daltonismo)
CORES_GRAF = {"nenhum": "#8a8985", "pm_seletivo": "#00b894", "wiener+pm_sel": "#6a4ce2", "unet": "#f47230",
              "mistura": "#257de0"}
ROT_GRAF = {"nenhum": "Sem filtro", "unet": "U-Net", "wiener+pm_sel": "Wiener + PM seletivo"}


def grafico(resumo, saida, modelo, ruido="branco"):
    import matplotlib
    matplotlib.use("Agg")  # só grava o PNG; funciona sem Tk
    import matplotlib.pyplot as plt
    cond = list(dict.fromkeys(resumo.condicao))
    rot = ["limpo" if c == "limpo" else f"{c[3:]} dB" for c in cond]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for fr in dict.fromkeys(resumo.frente):
        d = resumo[resumo.frente == fr].set_index("condicao").loc[cond]
        cor = CORES_GRAF.get(fr) or CORES_GRAF.get(fr.split("@")[0]) or L.CORES_VAR.get(fr, "#52514e")
        rot_fr = ROT_GRAF.get(fr) or (f"Mistura {fr.split('@')[1].replace('.', ',')}" if "@" in fr
                                      else L.ROTULOS_VAR.get(fr, fr))
        ax.errorbar(range(len(cond)), d.WER, yerr=[d.WER - d.WER_ic_lo, d.WER_ic_hi - d.WER], color=cor, lw=2,
                    marker="o", ms=5, capsize=3, label=rot_fr)
    ax.set_xticks(range(len(cond)), rot)
    ax.set_xlabel(f"Condição (SNR do ruído {ruido} adicionado)")
    ax.set_ylabel("WER (%)  ↓")
    ax.set_title(f"Whisper {modelo}: WER por condição e técnica de realce (barras = IC 95%)")
    ax.legend()
    fig.savefig(saida, bbox_inches="tight")


# ----------------------------------------------------------------------
def carregar_modelo(nome, device, threads):
    """auto: usa CUDA se existir e funcionar, senão CPU. Retorna (modelo, dispositivo_usado)."""
    import numpy as np
    from faster_whisper import WhisperModel
    if device in ("auto", "cuda"):
        try:
            import ctranslate2
            if ctranslate2.get_cuda_device_count() > 0:
                m = WhisperModel(nome, device="cuda", compute_type="float16")
                list(m.transcribe(np.zeros(16000, dtype="float32"), language="pt")[0])  # teste real
                return m, "cuda"
            motivo = "nenhuma GPU CUDA encontrada"
        except Exception as e:
            motivo = f"{type(e).__name__}: {e}"
        print(f"CUDA indisponível ({motivo}); usando CPU.")
    return WhisperModel(nome, device="cpu", compute_type="int8", cpu_threads=threads), "cpu"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifesto", default="data/manifests/lapsbm.csv")
    ap.add_argument("--split", default="test")
    ap.add_argument("--modelo", default="tiny", help="tiny | base | small | medium")
    ap.add_argument("--por-locutor", type=int, default=3)
    ap.add_argument("--snrs", type=float, nargs="*", default=[20, 10, 5, 0], help="vazio + sem --sem-limpo = só limpo")
    ap.add_argument("--frentes", nargs="+", default=FRENTES, choices=FRENTES + ["mistura"],
                    help="'mistura' = λ·unet + (1-λ)·original, um por valor de --lambdas")
    ap.add_argument("--lambdas", type=float, nargs="+", default=[0.5], help="pesos da frente 'mistura'")
    ap.add_argument("--papel", choices=["laps_dev", "laps_test"],
                    help="protocolo v2: falas do splits_v2.csv e ruído de ruido_det (laps_test: usar UMA vez)")
    ap.add_argument("--splits", default="data/manifests/splits_v2.csv")
    ap.add_argument("--sem-limpo", action="store_true", help="não roda a condição limpo (já medida em outra rodada)")
    ap.add_argument("--beam", type=int, default=5)
    ap.add_argument("--threads", type=int, default=max(4, (os.cpu_count() or 8) // 2))
    ap.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"])
    ap.add_argument("--unet", default="modelos/unet_v1/best.pt", help="modelo treinado (frentes unet*)")
    ap.add_argument("--ruido", default="branco", choices=["branco", "rosa", "marrom", "babble"])
    ap.add_argument("--saida", default="resultados_asr")
    a = ap.parse_args()
    if "nenhum" not in a.frentes:
        a.frentes = ["nenhum"] + a.frentes
    if "mistura" in a.frentes:
        k = a.frentes.index("mistura")
        a.frentes[k:k + 1] = [f"mistura@{l:g}" for l in a.lambdas]

    modelo, disp = carregar_modelo(a.modelo, a.device, a.threads)
    print(f"Dispositivo: {disp}")

    def asr(audio):
        segs, _ = modelo.transcribe(audio, language="pt", beam_size=a.beam, condition_on_previous_text=False,
                                    without_timestamps=True)
        return " ".join(s.text.strip() for s in segs)

    falas = escolher_falas(a.manifesto, a.split, a.por_locutor, papel=a.papel, splits=a.splits)
    CFG["tipo"] = a.ruido
    CFG["det"] = a.papel is not None
    if any(f.startswith(("unet", "mistura")) for f in a.frentes):
        import sys as _sys
        from pathlib import Path as _P
        _sys.path.insert(0, str(_P(__file__).resolve().parent / "treino"))
        from modelo import carregar
        CFG["unet"] = carregar(a.unet, "cpu")[0]
    if a.ruido == "babble":
        CFG["pool"] = [(r.speaker, (lambda x: x - x.mean())(sf.read(r.wav, dtype="float32")[0])) for r in falas.itertuples()]
    print(f"{len(falas)} falas ({falas.speaker.nunique()} locutores) | modelo {a.modelo} | frentes {a.frentes} | SNRs {a.snrs}")
    df = rodar(asr, falas, a.frentes, [int(s) if float(s).is_integer() else s for s in a.snrs], com_limpo=not a.sem_limpo)

    out = Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / f"falas_{a.modelo}.csv", index=False)
    resumo = resumir(df, a.frentes)
    resumo.to_csv(out / f"resumo_{a.modelo}.csv", index=False)
    grafico(resumo, out / f"wer_{a.modelo}.png", a.modelo, a.ruido)

    dur = falas.dur_s.sum() * len(a.frentes) * ((not a.sem_limpo) + len(a.snrs))
    print(f"\nTempo de reconhecimento: {df.attrs['tempo_asr_s'] / 60:.1f} min para {dur / 60:.0f} min de áudio "
          f"(fator {df.attrs['tempo_asr_s'] / dur:.2f}x)")
    print("\n=== WER (%) — linhas: técnica | colunas: condição ===")
    print(resumo.pivot(index="frente", columns="condicao", values="WER").reindex(a.frentes)[list(dict.fromkeys(resumo.condicao))].round(1).to_string())
    print("\n=== Variação do WER vs. 'nenhum' (pontos percentuais; IC 95%) ===")
    d = resumo[resumo.frente != "nenhum"].copy()
    d["delta"] = d.apply(lambda r: f"{r.delta_vs_nenhum:+.1f} [{r.delta_lo:+.1f}, {r.delta_hi:+.1f}] {r.efeito}", axis=1)
    print(d.pivot(index="frente", columns="condicao", values="delta").reindex(a.frentes[1:])[list(dict.fromkeys(resumo.condicao))].to_string())
    print(f"\nSalvo em {out.resolve()}")


if __name__ == "__main__":
    main()
