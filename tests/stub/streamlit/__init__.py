"""Stub mínimo de Streamlit para prueba de humo (no es parte del proyecto)."""
import os, contextlib, itertools
MODO = os.environ.get("STUB_MODO", "a")
LOG = []
class _Ctx:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def __getattr__(self, k): return _fn(k)
def _fn(nombre):
    def f(*a, **k):
        LOG.append(nombre)
        if nombre in ("columns",):
            n = a[0] if a else 2
            n = len(n) if isinstance(n, (list, tuple)) else n
            return [_Ctx() for _ in range(n)]
        if nombre == "tabs": return [_Ctx() for _ in a[0]]
        if nombre in ("container", "expander", "form", "spinner", "status", "sidebar"): return _Ctx()
        if nombre == "slider":
            lo, hi, df = (a[1], a[2], a[3]) if len(a) > 3 else (0, 1, 0)
            return hi if MODO == "b" else df
        if nombre in ("selectbox", "radio"):
            ops = a[1] if len(a) > 1 else [None]
            ops = list(ops)
            return ops[-1] if MODO == "b" and len(ops) > 1 else ops[0]
        if nombre == "multiselect":
            ops = list(a[1]) if len(a) > 1 else []
            return ops[:5] if MODO == "b" else []
        if nombre in ("checkbox", "button", "toggle"): return MODO == "b"
        if nombre in ("file_uploader", "camera_input", "text_input"): return None
        if nombre == "number_input": return 1
        return None
    return f
class _Mod:
    def __getattr__(self, k): return _fn(k)
sidebar = _Mod()
def cache_data(*a, **k):
    if a and callable(a[0]): return a[0]
    return lambda fn: fn
cache_resource = cache_data
class _SS(dict):
    def __getattr__(self, k): return self.get(k)
    def __setattr__(self, k, v): self[k] = v
session_state = _SS()
def stop(): raise SystemExit("st.stop()")
def __getattr__(k): return _fn(k)
