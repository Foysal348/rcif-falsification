"""Variant fit procedures. The authors' repo is NOT modified; these re-implement the two
fit functions from rcif/methods.py with only the validation-weight line changed, plus a
wrapper that swaps LPSolution.entering_direction for the V3 argmin rule."""
import copy

import numpy as np
from rcif.lp import LPSolution
from rcif.scoring import rcif_scores, spo_plus_influence_scores
from rcif.methods import _bind

_ORIG_ENTERING = LPSolution.entering_direction


def entering_argmin(self, c_true):
    """V3: among nonbasic directions with finite margin that c_true violates
    (delta_k . c_true < 0) -- the same candidate set as the shipped rule -- return the one
    with the SMALLEST margin s_k/||delta_k|| (shipped code returns the last index ks[-1])."""
    m = self.margins()
    ks = np.flatnonzero(np.isfinite(m) & (self.directions @ c_true < 0))
    return int(ks[np.argmin(m[ks])]) if len(ks) else None


def rcif_iter(model, solver, Z_train, y_train, Z_val, y_val, scheme="directed",
              lam=0.05, n_iter=5, val_weight="max", record=None, **extra):
    """Copy of methods.fit_rcif_exp_iterative; val_weight 'max' (= shipped) or a number.
    If `record` is a list, the validation weight used at each refit is appended to it."""
    model.fit(Z_train, y_train, warm_start=False)
    n = len(Z_train)
    Z, y = np.vstack([Z_train, Z_val]), np.vstack([y_train, y_val])
    cumulative = np.zeros(n)
    for _ in range(n_iter):
        cumulative += rcif_scores(model, solver, Z_train, y_train, Z_val, y_val, scheme=scheme)
        w = np.exp(lam * cumulative)
        w = w / w.sum() * n
        vw = w.max() if val_weight == "max" else float(val_weight)
        if record is not None:
            record.append(vw)
        model.fit(Z, y, sample_weight=np.concatenate([w, np.full(len(Z_val), vw)]))
    return model


def spo_infl(model, solver, Z_train, y_train, Z_val, y_val, lr=0.01, n_iter=5,
             val_weight=1.0, **extra):
    """Copy of methods.fit_spo_influence.
    val_weight: 1.0 (= shipped), 'max' (own max at each refit), a number, or
    'rcif_schedule' (the exact per-refit validation weights shipped RCIF uses on this seed)."""
    schedule = None
    if val_weight == "rcif_schedule":
        schedule = []
        rcif_iter(copy.deepcopy(model), solver, Z_train, y_train, Z_val, y_val, record=schedule)
    model.fit(Z_train, y_train, warm_start=False)
    n = len(Z_train)
    Z, y = np.vstack([Z_train, Z_val]), np.vstack([y_train, y_val])
    w = np.ones(n)
    for it in range(n_iter):
        d = spo_plus_influence_scores(model, solver, Z_train, y_train, Z_val, y_val)
        w = np.maximum(w - lr * d, 0.0)
        w = w / w.sum() * n if w.sum() > 0 else np.ones(n)
        if schedule is not None:
            vw = schedule[it]
        elif val_weight == "max":
            vw = w.max()
        else:
            vw = float(val_weight)
        model.fit(Z, y, sample_weight=np.concatenate([w, np.full(len(Z_val), vw)]))
    return model


def with_argmin(fn):
    def wrapped(*a, **k):
        LPSolution.entering_direction = entering_argmin
        try:
            return fn(*a, **k)
        finally:
            LPSolution.entering_direction = _ORIG_ENTERING
    return wrapped


def variant_methods():
    return {
        "V1": {"Iterative Exp. Directed": _bind(rcif_iter, val_weight=1.0),
               "SPO Influence Weight": _bind(spo_infl, val_weight=1.0)},
        "V2": {"Iterative Exp. Directed": _bind(rcif_iter, val_weight="max"),
               "SPO Influence Weight": _bind(spo_infl, val_weight="max")},
        "V3": {"Iterative Exp. Directed": with_argmin(_bind(rcif_iter, val_weight="max")),
               "SPO Influence Weight": _bind(spo_infl, val_weight="max")},
        # Alternative readings of "the maximum weight given to any training point" (p. 8).
        # RCIF is the shipped method in V4; only SPO's validation weight changes.
        "V4": {"Iterative Exp. Directed": _bind(rcif_iter, val_weight="max"),
               "SPO Influence Weight": _bind(spo_infl, val_weight="rcif_schedule")},
        "V5": {"Iterative Exp. Directed": _bind(rcif_iter, val_weight=2.0),
               "SPO Influence Weight": _bind(spo_infl, val_weight=2.0)},
        "V6": {"Iterative Exp. Directed": _bind(rcif_iter, val_weight=3.0),
               "SPO Influence Weight": _bind(spo_infl, val_weight=3.0)},
    }
