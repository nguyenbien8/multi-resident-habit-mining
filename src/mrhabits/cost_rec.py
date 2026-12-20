"""Đo chi phí học thêm tuần cuối ở tầng nhận dạng (chạy khi máy rảnh): ``python -m mrhabits.cost_rec``."""
import time

import pandas as pd

from .experiments_v2 import OUT, blocks, prepare
from .incremental import BlockForest, SingleForest

if __name__ == "__main__":
    rows = []
    for h in ("cairo", "tulum1", "tulum2"):
        H, ev, di, acts, Y, X = prepare(h)
        bl = blocks(len(H.days)); m = BlockForest(len(acts))
        for lo, hi in bl:
            s = (di >= lo) & (di < hi); t = time.perf_counter(); m.learn_block(X[s], Y[s]); a = time.perf_counter() - t
        s = di < bl[-1][1]; t = time.perf_counter(); SingleForest(len(acts)).fit(X[s], Y[s], di[s]); b = time.perf_counter() - t
        rows.append({"home": h, "phcl_s": a, "retrain_s": b, "phcl_kept": len(m.buf[0]), "retrain_kept": int(s.sum())})
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(OUT / "cost_rec.csv", index=False)
