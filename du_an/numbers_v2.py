"""Sinh bảng số liệu cho báo cáo và slide từ results_v2/. Phần nhận xét chữ nằm ở texts_v2.json."""
import json
import pickle
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "results_v2"
HM = ["cairo", "tulum1", "tulum2"]
HN = ["Cairo", "Tulum1", "Tulum2"]
VN = {"Wake": "Thức dậy", "Sleep": "Đi ngủ", "Work": "Làm việc", "Take_Medicine": "Uống thuốc", "Breakfast": "Ăn sáng", "Lunch": "Ăn trưa", "Dinner": "Ăn tối",
      "Laundry": "Giặt đồ", "Leave_Home": "Rời nhà", "Night_Wandering": "Đi lại ban đêm", "Bed_to_Toilet": "Đi vệ sinh đêm"}


def n(x, k=3):
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else str(Decimal(str(round(float(x), 9))).quantize(Decimal(1).scaleb(-k), ROUND_HALF_UP)).replace(".", ",")


def th(x):
    return f"{int(x):,}".replace(",", ".")


def table(head, rows, al=None):
    """Bảng markdown; cột đầu căn trái và rộng hơn."""
    al = al or ([6] + [3] * (len(head) - 1))
    sep = "|" + "|".join((":" + "-" * w) if i == 0 else ":" + "-" * w + ":" for i, w in enumerate(al)) + "|"
    return "\n".join(["| " + " | ".join(head) + " |", sep] + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def rec_table():
    d = pd.concat([pd.read_csv(R / f"rec_{h}.csv") for h in HM])
    sh = pd.concat([pd.read_csv(R / f"delay_sh_{h}.csv") for h in HM])
    d = pd.concat([d, sh[sh.method == "arf_delay"]])
    p = d.groupby(["method", "home"])["macro_f1"].mean().unstack()[HM]
    p["mean"] = p.mean(axis=1)
    return d, p


def tokens():
    t = {}
    # Dữ liệu
    f = [("Cairo", "56", 27, 322592, 598, 13, "50%"), ("Tulum1", "84", 16, 232690, 1513, 10, "40%"), ("Tulum2", "137", 31, 536778, 12535, 16, "2%")]
    wk = {"Cairo": 6, "Tulum1": 10, "Tulum2": 17}
    t["T_DATA"] = table(["Nhà", "Số ngày", "Số khối sau khởi tạo", "Cảm biến chuyển động", "Sự kiện ON", "Lần thực hiện", "Loại hoạt động", "Lần có ghi người"],
                        [[a, b, wk[a], c, th(e), th(g), k, q] for a, b, c, e, g, k, q in f], [4, 3, 4, 4, 4, 4, 4, 4])
    # Nhãn tức thời
    nc = {h: pd.read_csv(R / f"delay_sh_{h}.csv").groupby("method")["macro_f1"].mean() for h in HM}
    arf = {h: pd.read_csv(R / f"arf_{h}.csv")["macro_f1"].mean() for h in HM}
    v1, v3 = [nc[h]["nochange"] for h in HM], [nc[h]["arf_delay"] for h in HM]
    t["T_NOCHANGE"] = table(["Phương pháp", "Nhãn đến", *HN], [["Lặp lại nhãn vừa rồi (không học)", "Tức thời", *map(n, v1)],
                            ["ARF, nhãn gộp", "Tức thời", *[n(arf[h]) for h in HM]], ["ARF, nhãn gộp", "Cuối tuần", *map(n, v3)]], [8, 4, 3, 3, 3])
    t["nc_lo"], t["nc_hi"], t["ad_lo"], t["ad_hi"] = n(min(v1), 2), n(max(v1), 2), n(min(v3), 2), n(max(v3), 2)
    # Tầng 2
    d, p = rec_table()
    nm = [("static", "Học một lần"), ("arf_delay", "ARF, nhãn trễ"), ("last", "Chỉ học tuần mới nhất"), ("retrain", "Huấn luyện lại toàn bộ"), ("rifk", "**PHCL, tầng 2**")]
    t["T_REC"] = table(["Phương pháp", *HN, "Trung bình"], [[b, *[n(x) for x in p.loc[a]]] for a, b in nm], [8, 3, 3, 3, 4])
    ab = [("rifk", "**Đầy đủ**"), ("rifk-replay", "Bỏ bộ đệm phát lại"), ("rifk-class", "Một trọng số chung cho mọi hoạt động")]
    t["T_RECABL"] = table(["Phiên bản", *HN, "Trung bình"], [[b, *[n(x) for x in p.loc[a]]] for a, b in ab], [8, 3, 3, 3, 4])
    # TN2
    S = json.loads((R / "habit_summary.json").read_text(encoding="utf-8")); E = S["env"]
    lag = lambda k: [n(x, 1) for x in E[k]["lag"]]
    t["T_ENV"] = table(["Phương pháp", "F1 trung bình", "Sau MT2 (ngày)", "Sau MT3 (ngày)", "Sau MT4 (ngày)"],
                       [[("**PHCL**" if k == "PHCL" else k), f"{n(E[k]['mean'])} ± {n(E[k]['std'])}", *lag(k)] for k in
                        ("Học một lần", "Quét toàn bộ lịch sử", "Quét cửa sổ gần nhất", "Kiểu CASAS/PAM", "PHCL")], [7, 5, 4, 4, 4])
    t["T_ENVABL"] = table(["Phiên bản", "F1 trung bình", "Sau MT2 (ngày)", "Sau MT3 (ngày)", "Sau MT4 (ngày)"],
                          [[b, f"{n(E[k]['mean'])} ± {n(E[k]['std'])}", *lag(k)] for k, b in
                           (("PHCL", "**Đầy đủ**"), ("PHCL không ngủ", "Bỏ trạng thái ngủ"), ("PHCL không gộp", "Bỏ gộp nút"), ("PHCL một độ mạnh", "Chỉ một độ mạnh"))], [7, 5, 4, 4, 4])
    ev = pd.read_csv(R / "env.csv"); ev = ev[ev.day >= 21].groupby(["method", "env"]).f1.mean().unstack()
    t["T_ENVPHASE"] = table(["Phương pháp", "MT2: học mới", "MT3: bỏ cái đã ngừng", "MT4: nhớ lại"],
                            [[("**PHCL**" if k == "PHCL" else k), *[n(x) for x in ev.loc[k]]] for k in
                             ("Học một lần", "Quét toàn bộ lịch sử", "Quét cửa sổ gần nhất", "Kiểu CASAS/PAM", "PHCL")], [7, 4, 5, 4])
    rs = pd.read_csv(R / "response.csv")
    t["T_RESP"] = table(["Xác suất làm mỗi ngày", "Nhận lần đầu", "Cho ngủ", "Cho ngủ, theo công thức", "Nhớ lại (có ngủ)", "Học lại (xóa hẳn)"],
                        [[n(r.p, 2), n(r.learn, 1), n(r.sleep, 1), n(r.theory_sleep, 1), n(r.recall, 1), n(r.relearn, 1)] for r in rs.itertuples()], [4, 4, 4, 5, 4, 4])
    # TN3, TN4
    q = pd.read_csv(R / "real.csv"); g = q[q.source == "nhãn thật"]
    get = lambda m, c: [g[(g.home == h) & (g.method == m)][c].item() for h in HM]
    rows = []
    for m in ("Học một lần", "Quét toàn bộ lịch sử", "Quét cửa sổ gần nhất", "Kiểu CASAS/PAM", "PHCL"):
        P, Re, F = get(m, "P"), get(m, "R"), get(m, "F1")
        rows.append([("**PHCL**" if m == "PHCL" else m), *[f"{n(a, 2)} / {n(b, 2)} / **{n(c)}**" for a, b, c in zip(P, Re, F)], n(np.mean(F))])
    t["T_REAL"] = table(["Phương pháp (P / R / F1)", *HN, "F1 trung bình"], rows, [5, 7, 7, 7, 4])
    e = q[(q.source != "nhãn thật") & (q.method == "PHCL")].pivot(index="source", columns="home", values="F1")
    sn = [("static", "Học một lần"), ("arf_delay", "ARF, nhãn trễ"), ("last", "Chỉ học tuần mới nhất"), ("retrain", "Huấn luyện lại toàn bộ"), ("rifk", "**PHCL, tầng 2**")]
    rows = [[b, *[n(e.loc[a, h]) for h in HM], n(e.loc[a, HM].mean())] for a, b in sn]
    F = get("PHCL", "F1"); rows.append(["*Nhãn thật (tham chiếu)*", *map(n, F), n(np.mean(F))])
    t["T_E2E"] = table(["Nguồn lần thực hiện", *HN, "Trung bình"], rows, [8, 3, 3, 3, 4])
    # Chi phí
    c = pd.read_csv(R / "cost.csv").set_index("home"); w = pd.read_csv(R / "cost_rec.csv").set_index("home")
    t["T_COST"] = table(["Đại lượng", *HN], [
        ["Tầng 2, học một tuần: PHCL (giây)", *[n(w.loc[h, "phcl_s"], 1) for h in HM]],
        ["Tầng 2, học một tuần: huấn luyện lại (giây)", *[n(w.loc[h, "retrain_s"], 1) for h in HM]],
        ["Số sự kiện phải giữ: PHCL", *[th(w.loc[h, "phcl_kept"]) for h in HM]],
        ["Số sự kiện phải giữ: huấn luyện lại", *[th(w.loc[h, "retrain_kept"]) for h in HM]],
        ["Tầng 3, học một ngày: PHCL (mili giây)", *[n(c.loc[h, "mem_ms"], 1) for h in HM]],
        ["Tầng 3, học một ngày: quét toàn bộ (mili giây)", *[n(c.loc[h, "scan_ms"], 1) for h in HM]],
        ["Tầng 3, số phần tử phải giữ: PHCL (nút)", *[th(c.loc[h, "nodes"]) for h in HM]],
        ["Tầng 3, số phần tử phải giữ: quét toàn bộ (lần thực hiện)", *[th(c.loc[h, "episodes"]) for h in HM]]], [11, 3, 3, 3])
    # Ví dụ chạy
    from trace_example import rows as tr
    X = {r[0]: r for r in tr()}; st = {"candidate": "ứng viên", "active": "hoạt động", "dormant": "ngủ"}
    out = []
    for day in (4, 5, 20, 21, 25, 28, 35, 36, 37, 43):
        _, h, N = X[day]
        a = next((z for z in N if z[0] < 8), None); b = next((z for z in N if z[0] > 8), None)
        hm = lambda v: f"{int(round(v * 60)) // 60:02d}:{int(round(v * 60)) % 60:02d}"
        ce = lambda z: ["–", "–"] if z is None else [f"{n(z[1], 2)} / {n(z[2], 2)}", st[z[3]]]
        out.append([day, hm(h), *ce(a), *ce(b)])
    t["TRACE"] = table(["Ngày", "Giờ uống thuốc", "Nút 7 giờ: dài / ngắn", "Trạng thái", "Nút 9 giờ: dài / ngắn", "Trạng thái"], out, [2, 4, 5, 4, 5, 4])
    # Bộ nhớ cuối cùng và F1 theo hoạt động ở Cairo
    from mrhabits.habit_stream import daily_stream
    from mrhabits.io import active_labels, load_home, motion_on
    from mrhabits.incremental import f1_cols
    from mrhabits.memory import HabitMemory, MemoryConfig
    H = load_home("cairo"); m = HabitMemory(MemoryConfig(**S["selected"]["mem"]))
    for day in daily_stream(H.episodes, H.days): m.update_day(day)
    rows = []
    for r, a, h, s in sorted(m.habits(), key=lambda z: (z[0], z[2])):
        if r != "H":
            k = VN[a[3:]]; q = 5 * round(h * 12); hh = f"{q // 60:02d}:{q % 60:02d}"
            rows.append([r, k, hh, n(s, 2), f"{r} thường {k.lower()} khoảng {hh}"])
    t["T_FINAL"] = table(["Cư dân", "Hoạt động", "Giờ", "Độ mạnh dài hạn", "Diễn giải"], rows, [2, 3, 2, 4, 10]); t["_final"] = rows
    z = pickle.load(open(R / "occ_cairo.pkl", "rb")); ev = motion_on(H.events); ev = ev[ev.day.isin(H.days[14:])].reset_index(drop=True)
    acts = sorted(H.episodes.activity.unique()); Y = active_labels(ev, H.episodes, acts)
    fs = {k: f1_cols(Y, active_labels(ev, z["occ"][k], acts)) for k in ("static", "retrain", "rifk")}
    sup = H.episodes[H.episodes.day.isin(H.days[14:])].activity.value_counts()
    nm2 = lambda a: f"{a[:2]}, {VN[a[3:]].lower()}" if a[:2] in ("R1", "R2") else VN[a]
    t["T_PERACT"] = table(["Hoạt động", "Số lần thực hiện", "Học một lần", "Huấn luyện lại", "PHCL"],
                          [[nm2(a), int(sup.get(a, 0)), *[n(fs[k][i], 2) for k in ("static", "retrain", "rifk")]] for i, a in enumerate(acts)], [7, 4, 4, 4, 3])
    tx = ROOT / "du_an/texts_v2.json"
    t.update(json.loads(tx.read_text(encoding="utf-8")) if tx.exists() else {})
    return t


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for k, v in tokens().items(): print(f"== {k}\n{v}\n")
