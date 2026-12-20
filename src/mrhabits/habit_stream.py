"""Dòng lần thực hiện theo ngày, cách chấm theo ngày kế tiếp và các cách học thói quen đối chứng."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from .habits import hour_of
from .memory import HabitMemory, cdiff

W = 0.5
GRID = np.arange(0, 1440, 5) / 60.0


def daily_stream(ep: pd.DataFrame, days: list) -> list[dict]:
    """Mỗi ngày một từ điển (cư dân, hoạt động) -> danh sách giờ bắt đầu."""
    pos = {d: i for i, d in enumerate(days)}
    out = [dict() for _ in days]
    for d, r, a, h in zip(ep["day"], ep["resident"], ep["activity"], hour_of(ep["start"])):
        if d in pos:
            out[pos[d]].setdefault((r, a), []).append(float(h))
    return out


def count_hits(pred: list, true: dict, w: float = W) -> np.ndarray:
    """[số thói quen xảy ra đúng giờ, số thói quen dự báo, số lần thực hiện]."""
    by: dict = {}
    for r, a, h in pred:
        by.setdefault((r, a), []).append(h)
    tp = 0
    for k, P in by.items():
        T = true.get(k)
        if T:
            C = np.abs((np.subtract.outer(P, T) + 12) % 24 - 12)
            i, j = linear_sum_assignment(np.where(C <= w, C, 1e3))
            tp += int((C[i, j] <= w).sum())
    return np.array([tp, len(pred), sum(map(len, true.values()))], float)


def prf(s) -> tuple[float, float, float]:
    p = s[0] / s[1] if s[1] else 0.0
    r = s[0] / s[2] if s[2] else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def _scan(h, day, n_obs, thr=0.5):
    """Quét cửa sổ ±30 phút (cùng thuật toán với habits._scan, viết gọn cho dòng ngày)."""
    inside = np.abs((h[None] - GRID[:, None] + 12) % 24 - 12) <= W
    u = np.unique(day)
    cnt = sum(inside[:, day == d].any(1).astype(int) for d in u)
    ok = cnt >= thr * n_obs
    if not ok.any():
        return []
    n = len(GRID)
    start = int(np.argmin(ok)) if not ok.all() else 0
    runs, cur = [], []
    for i in (np.arange(n) + start) % n:
        if ok[i]:
            cur.append(i)
        elif cur:
            runs.append(np.array(cur)); cur = []
    if cur:
        runs.append(np.array(cur))
    cand = []
    for r in runs:
        t = r[cnt[r] == cnt[r].max()]
        cand.append((int(cnt[r].max()), GRID[t[len(t) // 2]]))
    cen = []
    for _, c in sorted(cand, key=lambda x: -x[0]):
        if all(abs(cdiff(c, o)) >= 2 * W for o in cen):
            cen.append(c)
    out = []
    for c in sorted(cen):
        sel = inside[int(round(c * 12)) % n]
        hs = []
        for d in np.unique(day[sel]):
            x = h[sel & (day == d)]
            hs.append(x[np.argmin(np.abs((x - c + 12) % 24 - 12))])
        th = np.array(hs) * np.pi / 12
        out.append(float(np.arctan2(np.sin(th).mean(), np.cos(th).mean()) * 12 / np.pi % 24))
    return out


def scan_habits(hist: list[dict], thr: float = 0.5) -> list[tuple]:
    """Tìm thói quen bằng cách quét lại toàn bộ các ngày trong ``hist``."""
    keys = {k for g in hist for k in g}
    out = []
    for k in sorted(keys):
        h = [(x, i) for i, g in enumerate(hist) for x in g.get(k, [])]
        a = np.array([x for x, _ in h]); d = np.array([i for _, i in h])
        out += [(k[0], k[1], c) for c in _scan(a, d, len(hist), thr)]
    return out


def run_memory(stream, cfg, observe=None, trace=None):
    """Chấm theo kiểu dự báo trước rồi học sau: ngày i được dự báo bằng bộ nhớ tới ngày i−1."""
    m = cfg if hasattr(cfg, 'update_day') else HabitMemory(cfg)
    S = []
    for i, g in enumerate(stream):
        S.append(count_hits([x[:3] for x in m.habits()], g))
        m.update_day((observe or stream)[i])
        if trace is not None:
            trace.append((m.size(), [x[:3] for x in m.habits()]))
    return np.array(S), m


def run_scan(stream, window=None, observe=None, freeze=None, thr=0.5):
    """``window``: số ngày gần nhất được giữ (None = toàn bộ); ``freeze``: chỉ học đến ngày này."""
    obs = observe or stream
    S, cur = [], []
    for i, g in enumerate(stream):
        if i and (freeze is None or i <= freeze):
            cur = scan_habits(obs[(0 if window is None else max(0, i - window)):i], thr)
        S.append(count_hits(cur, g))
    return np.array(S)
