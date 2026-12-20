"""Thí nghiệm tầng bộ nhớ thói quen. Chạy: ``python -m mrhabits.experiments_habit`` (ghi ``results_v2/``).

TN2: bốn môi trường mô phỏng (20 hạt giống). TN3: nhãn thật của ba nhà, chọn tham số trên nửa đầu,
chấm trên nửa sau. TN4: đầu-cuối, bộ nhớ học từ lần thực hiện do tầng nhận dạng dự đoán.
"""

from __future__ import annotations

import itertools
import json
import pickle
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from .environments import simulate
from .habit_stream import count_hits, daily_stream, prf, run_memory, run_scan, scan_habits
from .io import load_home
from .memory import HabitMemory, MemoryConfig, PotentialMemory

OUT = Path("results_v2")
HOMES = ["cairo", "tulum1", "tulum2"]
WARM, DAYS, SEEDS = 14, 21, 20


def half(R, which):
    n = len(R)
    return R[WARM:n // 2] if which == "dev" else R[n // 2:]


def dev_score(Rs):
    return float(np.mean([prf(half(R, "dev").sum(0))[2] for R in Rs]))


def select(streams):
    """Mỗi cách được chọn tham số bằng F1 trung bình ba nhà trên nửa ĐẦU."""
    best = {}
    g = [dict(T_long=a, T_short=b, eta_min=e, phi=p, r_merge=0.5)
         for a, b, e, p in itertools.product((10, 14, 21), (3, 5), (0.1, 0.2), (0.4, 0.5))]
    best["mem"] = max(g, key=lambda k: dev_score([run_memory(s, MemoryConfig(**k))[0] for s in streams]))
    g = [dict(alpha=a, eps=e, theta=t) for a, e, t in itertools.product((.1, .2, .3, .4), (.03, .05, .1), (.3, .5, .7)) if a > e]
    best["pam"] = max(g, key=lambda k: dev_score([run_memory(s, PotentialMemory(**k))[0] for s in streams]))
    for name, wins in (("win", (14, 21, 28)), ("all", (None,))):
        g = [dict(window=w, thr=t) for w, t in itertools.product(wins, (.3, .4, .5))]
        best[name] = max(g, key=lambda k: dev_score([run_scan(s, **k) for s in streams]))
    return best


def f1_set(pred, truth):
    T: dict = {}
    for r, a, h in truth:
        T.setdefault((r, a), []).append(h)
    return prf(count_hits(pred, T))[2]


def learners(best):
    m = best["mem"]
    return {"PHCL": lambda: HabitMemory(MemoryConfig(**m)),
            "PHCL không ngủ": lambda: HabitMemory(MemoryConfig(**m, dormant=False)),
            "PHCL một độ mạnh": lambda: HabitMemory(MemoryConfig(**m, dual=False)),
            "PHCL không gộp": lambda: HabitMemory(MemoryConfig(**{**m, "r_merge": 0.0})),
            "Kiểu CASAS/PAM": lambda: PotentialMemory(**best["pam"]),
            "CASAS/PAM không gộp": lambda: PotentialMemory(**best["pam"], r_merge=0.0)}


def exp_env(best):
    rows = []
    for seed in range(SEEDS):
        st, tr, env = simulate(seed, DAYS)
        for k, mk in learners(best).items():
            t = []
            run_memory(st, mk(), trace=t)
            rows += [(k, seed, i, env[i], f1_set(t[i][1], tr[i]), t[i][0]) for i in range(len(st))]
        for k, w, th in (("Quét toàn bộ lịch sử", None, best["all"]["thr"]), ("Quét cửa sổ gần nhất", best["win"]["window"], best["win"]["thr"])):
            for i in range(len(st)):
                h = scan_habits(st[(0 if w is None else max(0, i + 1 - w)):i + 1], th)
                rows.append((k, seed, i, env[i], f1_set(h, tr[i]), sum(len(v) for g in st[(0 if w is None else max(0, i + 1 - w)):i + 1] for v in g.values())))
        h = scan_habits(st[:DAYS])
        rows += [("Học một lần", seed, i, env[i], f1_set(h, tr[i]) if i >= DAYS - 1 else 0.0, len(h)) for i in range(len(st))]
    d = pd.DataFrame(rows, columns=["method", "seed", "day", "env", "f1", "size"])
    d.to_csv(OUT / "env.csv", index=False)
    a = d[d.day >= DAYS].groupby(["method", "seed"])["f1"].mean().unstack(0)
    stat = {c: {"mean": a[c].mean(), "std": a[c].std(), "p_vs_PHCL": None if c == "PHCL" else float(wilcoxon(a["PHCL"], a[c]).pvalue) if (a["PHCL"] != a[c]).any() else 1.0} for c in a}
    # Số ngày để đạt lại F1 >= 0,9 sau mỗi lần đổi môi trường
    for c in a:
        x = d[d.method == c].pivot(index="seed", columns="day", values="f1").to_numpy()
        lag = []
        for e in (1, 2, 3):
            seg = x[:, e * DAYS:(e + 1) * DAYS] >= 0.9
            lag.append(np.mean([np.argmax(r) if r.any() else DAYS for r in seg]))
        stat[c]["lag"] = lag
    return stat


def exp_real(best, streams):
    rows = []
    M = {k: (lambda mk: lambda s, o=None: run_memory(s, mk(), observe=o))(mk) for k, mk in learners(best).items()}
    M["Quét cửa sổ gần nhất"] = lambda s, o=None: (run_scan(s, observe=o, **best["win"]), None)
    M["Quét toàn bộ lịch sử"] = lambda s, o=None: (run_scan(s, observe=o, **best["all"]), None)
    M["Học một lần"] = lambda s, o=None: (run_scan(s, None, o, WARM), None)
    for h, s in zip(HOMES, streams):
        for k, f in M.items():
            R, m = f(s)
            p, r, f1 = prf(half(R, "test").sum(0))
            rows.append({"home": h, "source": "nhãn thật", "method": k, "P": p, "R": r, "F1": f1, "dev_F1": prf(half(R, "dev").sum(0))[2],
                         "nodes": m.size() if m is not None else None})
        f = OUT / f"occ_{h}.pkl"
        if not f.exists():
            continue
        z = pickle.load(open(f, "rb"))
        src = dict(z["occ"])
        g = OUT / f"occ_arfdelay_sh_{h}.pkl"
        if g.exists():
            src["arf_delay"] = pickle.load(open(g, "rb"))
        # Hai tuần đầu dùng nhãn thật (giai đoạn khởi tạo), sau đó chỉ dùng dự đoán
        for name, occ in src.items():
            o = daily_stream(occ, z["days"])
            o[:WARM] = s[:WARM]
            for k in ("PHCL", "Kiểu CASAS/PAM", "Quét cửa sổ gần nhất", "Quét toàn bộ lịch sử"):
                R, _ = M[k](s, o)
                p, r, f1 = prf(half(R, "test").sum(0))
                rows.append({"home": h, "source": name, "method": k, "P": p, "R": r, "F1": f1})
    pd.DataFrame(rows).to_csv(OUT / "real.csv", index=False)


def exp_cost(best, streams):
    """Thời gian học thêm một ngày và lượng dữ liệu phải giữ, ở ngày cuối của mỗi nhà."""
    rows = []
    for h, s in zip(HOMES, streams):
        m = HabitMemory(MemoryConfig(**best["mem"]))
        for g in s[:-1]:
            m.update_day(g)
        import copy
        t = []
        for _ in range(30):
            c = copy.deepcopy(m); a = time.perf_counter(); c.update_day(s[-1]); t.append(time.perf_counter() - a)
        u = []
        for _ in range(5):
            a = time.perf_counter(); scan_habits(s); u.append(time.perf_counter() - a)
        rows.append({"home": h, "days": len(s), "mem_ms": 1e3 * np.median(t), "scan_ms": 1e3 * np.median(u),
                     "nodes": m.size(), "active": len(m.habits()), "episodes": int(sum(len(v) for g in s for v in g.values()))})
    pd.DataFrame(rows).to_csv(OUT / "cost.csv", index=False)


def main():
    OUT.mkdir(exist_ok=True)
    streams = []
    for h in HOMES:
        H = load_home(h)
        streams.append(daily_stream(H.episodes, H.days))
    best = select(streams)
    stat = exp_env(best)
    exp_real(best, streams)
    exp_cost(best, streams)
    (OUT / "habit_summary.json").write_text(json.dumps({"selected": best, "env": stat}, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    print(json.dumps({"selected": best, "env": stat}, ensure_ascii=False, indent=1, default=float))
    d = pd.read_csv(OUT / "real.csv")
    print(d.pivot_table(index=["source", "method"], columns="home", values="F1").assign(mean=lambda x: x.mean(1)).round(3).to_string())
    print(pd.read_csv(OUT / "cost.csv").round(2).to_string())


if __name__ == "__main__":
    main()
