"""Thí nghiệm học liên tục: học tiếp ở tầng nhận dạng (theo tuần) và đầu-cuối tới bộ nhớ thói quen.

Chạy: ``python -m mrhabits.experiments_v2 rec <nhà> [arf]`` (ghi vào ``results_v2/``).
Dữ liệu được đưa vào theo đúng thứ tự thời gian. Mỗi tuần: dự đoán trước, chấm điểm, rồi mới học.
"""

from __future__ import annotations

import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .incremental import BlockForest, SingleForest, f1_cols
from .io import active_labels, load_home, motion_on, resident_of
from .recognition import decode_episodes, window_features
from .topology import build_topology

OUT = Path("results_v2")
INIT_DAYS, BLOCK = 14, 7


def prepare(home: str):
    H = load_home(home)
    ev = motion_on(H.events).reset_index(drop=True)
    days = H.days
    di = ev["day"].map({d: i for i, d in enumerate(days)}).to_numpy()
    acts = sorted(H.episodes["activity"].unique())
    Y = active_labels(ev, H.episodes, acts).astype(np.uint8)
    topo = build_topology(ev[di < INIT_DAYS].reset_index(drop=True))   # chỉ dùng hai tuần đầu
    X = window_features(ev, topo, 20)
    return H, ev, di, acts, Y, X


def blocks(n_days: int):
    b = [(0, INIT_DAYS)]
    while b[-1][1] + BLOCK <= n_days:
        b.append((b[-1][1], b[-1][1] + BLOCK))
    return b


def macro(Y, B):
    """Macro-F1 trên các hoạt động có mặt trong tuần được chấm."""
    s = Y.sum(0) > 0
    return float(f1_cols(Y, B)[s].mean())


def run_rec(home: str, methods):
    H, ev, di, acts, Y, X = prepare(home)
    K = len(acts)
    bl = blocks(len(H.days))
    rows, preds = [], {}
    for name in methods:
        pred = np.zeros_like(Y)
        model = None
        for b, (lo, hi) in enumerate(bl):
            m = (di >= lo) & (di < hi)
            if b:
                t = time.perf_counter()
                pred[m] = model.predict(X[m])
                tp = time.perf_counter() - t
                rows.append({"home": home, "method": name, "block": b, "macro_f1": macro(Y[m], pred[m]),
                             "fit_s": fit_s, "pred_s": tp, "kept": kept})
            t = time.perf_counter()
            if name == "static":
                if b == 0:
                    model = SingleForest(K).fit(X[m], Y[m], di[m]); kept = int(m.sum())
            elif name == "retrain":
                a = di < hi
                model = SingleForest(K).fit(X[a], Y[a], di[a]); kept = int(a.sum())
            elif name == "last":
                model = SingleForest(K).fit(X[m], Y[m], di[m]); kept = int(m.sum())
            else:
                if b == 0:
                    kw = {"rifk": {}, "rifk-replay": {"replay": False}, "rifk-class": {"class_weighting": False}}[name]
                    model = BlockForest(K, **kw)
                    # ngưỡng ban đầu: chọn như SingleForest
                    model.th = SingleForest(K, 100).fit(X[m], Y[m], di[m]).th
                model.learn_block(X[m], Y[m]); kept = len(model.buf[0])
            fit_s = time.perf_counter() - t
        preds[name] = pred
        print(home, name, round(np.mean([r["macro_f1"] for r in rows if r["method"] == name]), 3),
              "fit tuần cuối", round(fit_s, 1), "s, giữ", kept, flush=True)
    OUT.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / f"rec_{home}.csv", index=False)
    occ = {k: decode_episodes(ev, p, acts, resident_of) for k, p in preds.items()}
    pickle.dump({"occ": occ, "days": H.days, "episodes": H.episodes, "blocks": bl}, open(OUT / f"occ_{home}.pkl", "wb"))


def run_arf(home: str, n_models: int = 10):
    """ARF + ADWIN trên nhãn gộp (Combined Label), là mô hình nền của LED-ARF (Chen, 2021).

    Giống cách chấm của luận án: dự đoán từng sự kiện rồi học ngay bằng nhãn đúng của sự kiện đó,
    tức là giả định có nhãn tức thời (lợi thế hơn cách học theo tuần).
    """
    from river import forest
    H, ev, di, acts, Y, X = prepare(home)
    lab = ["|".join(acts[k] for k in np.flatnonzero(y)) for y in Y]
    ix = {a: i for i, a in enumerate(acts)}
    model = forest.ARFClassifier(n_models=n_models, seed=0)
    pred = np.zeros_like(Y)
    cols = list(range(X.shape[1]))
    t = time.time()
    for i, x in enumerate(X.tolist()):
        d = dict(zip(cols, x))
        p = model.predict_one(d)
        if p:
            for a in p.split("|"):
                pred[i, ix[a]] = 1
        model.learn_one(d, lab[i])
        if i % 50000 == 0:
            print(home, "arf", i, len(X), round(time.time() - t), flush=True)
    rows = []
    for b, (lo, hi) in enumerate(blocks(len(H.days))):
        m = (di >= lo) & (di < hi)
        if b:
            rows.append({"home": home, "method": "arf", "block": b, "macro_f1": macro(Y[m], pred[m]),
                         "fit_s": (time.time() - t) * m.sum() / len(X), "pred_s": 0, "kept": 0})
    pd.DataFrame(rows).to_csv(OUT / f"arf_{home}.csv", index=False)
    pickle.dump({"occ": decode_episodes(ev, pred, acts, resident_of), "labels": len(set(lab))}, open(OUT / f"occ_arf_{home}.pkl", "wb"))
    print(home, "arf", np.mean([r["macro_f1"] for r in rows]), "nhãn gộp", len(set(lab)), flush=True)


def run_delayed(home: str, shuffle: bool = False, n_models: int = 10):
    """Hai phép kiểm tra cách chấm của luận án Chen.

    - ``nochange``: lặp lại nhãn đúng của sự kiện ngay trước (không học gì).
    - ``arf_delay``: ARF như trên, nhưng nhãn chỉ đến vào cuối tuần: dự đoán cả tuần rồi mới học.
      ``shuffle``: xáo trộn sự kiện trong tuần trước khi học, để cây không lệch về nhãn cuối tuần.
    """
    from river import forest
    H, ev, di, acts, Y, X = prepare(home)
    bl = blocks(len(H.days))
    nc = np.vstack([np.zeros((1, Y.shape[1]), np.uint8), Y[:-1]])
    lab = ["|".join(acts[k] for k in np.flatnonzero(y)) for y in Y]
    ix = {a: i for i, a in enumerate(acts)}
    model = forest.ARFClassifier(n_models=n_models, seed=0)
    pred = np.zeros_like(Y)
    cols = list(range(X.shape[1]))
    rows = []
    for b, (lo, hi) in enumerate(bl):
        idx = np.flatnonzero((di >= lo) & (di < hi))
        D = [dict(zip(cols, x)) for x in X[idx].tolist()]
        if b:
            for i, d in zip(idx, D):
                q = model.predict_one(d)
                if q:
                    for a in q.split("|"):
                        pred[i, ix[a]] = 1
            rows += [{"home": home, "method": "nochange", "block": b, "macro_f1": macro(Y[idx], nc[idx])},
                     {"home": home, "method": "arf_delay", "block": b, "macro_f1": macro(Y[idx], pred[idx])}]
            print(rows[-2:], flush=True)
        order = np.random.default_rng(b).permutation(len(idx)) if shuffle else np.arange(len(idx))
        for j in order:
            model.learn_one(D[j], lab[idx[j]])
    tag = "_sh" if shuffle else ""
    pd.DataFrame(rows).to_csv(OUT / f"delay{tag}_{home}.csv", index=False)
    pickle.dump(decode_episodes(ev, pred, acts, resident_of), open(OUT / f"occ_arfdelay{tag}_{home}.pkl", "wb"))
    print(home, pd.DataFrame(rows).groupby("method")["macro_f1"].mean().to_dict(), flush=True)



if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if sys.argv[1] == "rec":
        run_rec(sys.argv[2], sys.argv[3:] or ["static", "last", "retrain", "rifk", "rifk-replay", "rifk-class"])
    elif sys.argv[1] == "delay":
        run_delayed(sys.argv[2], "shuffle" in sys.argv)
    else:
        run_arf(sys.argv[2])
