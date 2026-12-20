"""Ví dụ chạy từng bước của bộ nhớ thói quen (bảng trong mục 3.5), tính bằng mã nguồn thật."""
import json
from pathlib import Path
import numpy as np
from mrhabits.memory import HabitMemory, MemoryConfig

R = Path(__file__).resolve().parent.parent / "results_v2"


def rows():
    best = json.loads((R / "habit_summary.json").read_text(encoding="utf-8"))["selected"]["mem"]
    m = HabitMemory(MemoryConfig(**best)); rng = np.random.default_rng(1); k = ("R2", "Uống thuốc"); out = []
    for d in range(1, 46):
        h = (7.0 if d <= 20 or d > 35 else 9.0) + rng.normal(0, .15)
        m.update_day({k: [h]})
        out.append((d, h, [(n.c, *m.strength(n), n.state) for n in sorted(m.nodes[k], key=lambda n: n.c)]))
    return out


if __name__ == "__main__":
    for r in rows():
        print(r[0], round(r[1], 2), [(round(a, 2), round(b, 2), round(c, 2), s) for a, b, c, s in r[2]])
