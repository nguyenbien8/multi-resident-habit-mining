"""Dòng mô phỏng bốn môi trường, để kiểm tra khả năng học mới và nhớ cũ của bộ nhớ thói quen."""

from __future__ import annotations

import numpy as np

BASE = {("R1", "Wake"): 6.5, ("R1", "Work"): 9.0, ("R1", "Sleep"): 21.0,
        ("R2", "Wake"): 7.0, ("R2", "Take_Medicine"): 7.25, ("R2", "Sleep"): 20.5,
        ("H", "Breakfast"): 7.5, ("H", "Dinner"): 18.0}


def schedule() -> list[dict]:
    """MT1: nếp ban đầu. MT2: R2 đổi giờ thuốc, có thêm việc mới. MT3: R1 đi vắng. MT4: trở lại nếp MT1."""
    e1 = dict(BASE)
    e2 = {**BASE, ("R2", "Take_Medicine"): 9.0, ("R2", "Exercise"): 16.0}
    e3 = {k: v for k, v in e2.items() if k[0] != "R1"}
    return [e1, e2, e3, dict(BASE)]


def simulate(seed: int, days: int = 21, p: float = 0.85, sd_min: float = 12.0, noise: float = 0.3):
    """Trả về (dòng theo ngày, thói quen thật theo ngày, chỉ số môi trường)."""
    rng = np.random.default_rng(seed)
    stream, truth, env = [], [], []
    for e, sch in enumerate(schedule()):
        for _ in range(days):
            g: dict = {}
            for k, h in sch.items():
                if rng.random() < p:
                    g.setdefault(k, []).append(float((h + rng.normal(0, sd_min / 60)) % 24))
                if rng.random() < noise:                     # lần làm ngẫu nhiên, không phải thói quen
                    g.setdefault(k, []).append(float(rng.uniform(0, 24)))
            stream.append(g)
            truth.append([(r, a, h) for (r, a), h in sch.items()])
            env.append(e)
    return stream, truth, np.array(env)
