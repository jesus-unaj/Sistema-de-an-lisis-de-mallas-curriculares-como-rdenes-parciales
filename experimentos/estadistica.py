"""Estadística del experimento: mediana con bootstrap, Wilcoxon, tamaño del efecto."""
import numpy as np
from scipy import stats


def ic_bootstrap_mediana(x, nivel=0.95, B=2000, semilla=12345):
    rng = np.random.default_rng(semilla)
    x = np.asarray(x, dtype=float)
    med = np.median(x[rng.integers(0, len(x), size=(B, len(x)))], axis=1)
    a = (1 - nivel) / 2
    return float(np.quantile(med, a)), float(np.quantile(med, 1 - a))


def wilcoxon_unilateral(a, b):
    """H1: a > b (pareado). Devuelve (p, delta) con delta = P(a>b) - P(a<b)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = a - b
    delta = float(np.mean(d > 0) - np.mean(d < 0))
    if np.all(d == 0):
        return 1.0, 0.0
    p = float(stats.wilcoxon(d, alternative="greater").pvalue)
    return p, delta


def clopper_pearson(k, n, nivel=0.95):
    a = 1 - nivel
    lo = 0.0 if k == 0 else float(stats.beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi
