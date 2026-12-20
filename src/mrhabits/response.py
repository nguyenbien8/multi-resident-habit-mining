"""Thời gian đáp ứng của bộ nhớ: nhận thói quen mới, cho ngủ, nhớ lại. ``python -m mrhabits.response``."""
import json

import numpy as np
import pandas as pd

from .experiments_habit import OUT
from .memory import ACTIVE, HabitMemory, MemoryConfig


def run(p, cfg, dormant, n=4000, gap=21, seed=0):
    """Làm đều 30 ngày với xác suất p, nghỉ ``gap`` ngày, rồi làm lại 30 ngày."""
    r, k, out = np.random.default_rng(seed), ("a", "b"), []
    for _ in range(n):
        m, t = HabitMemory(MemoryConfig(**cfg, dormant=dormant)), []
        for days, q, want in ((30, p, True), (gap, 0, False), (30, p, True)):
            first = days
            for d in range(1, days + 1):
                m.update_day({k: [7.0]} if r.random() < q else {})
                if first == days and any(x.state == ACTIVE for x in m.nodes.get(k, [])) == want:
                    first = d
            t.append(first)
        out.append(t)
    return np.mean(out, 0)


if __name__ == "__main__":
    cfg = json.loads((OUT / "habit_summary.json").read_text(encoding="utf-8"))["selected"]["mem"]
    rows = []
    for p in (0.95, 0.85, 0.70, 0.55):
        a, b = run(p, cfg, True), run(p, cfg, False)
        rows.append({"p": p, "learn": a[0], "sleep": a[1], "recall": a[2], "relearn": b[2], "theory_sleep": cfg["T_short"] * np.log(p / 0.2)})
    pd.DataFrame(rows).to_csv(OUT / "response.csv", index=False)
    print(pd.DataFrame(rows).round(2))
