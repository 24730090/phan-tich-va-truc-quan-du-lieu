"""Vẽ hình quy trình phân tích cho mục 3 báo cáo: reports/figures/quy_trinh.png.

Chạy độc lập từ gốc repo:  .venv/bin/python scripts/draw_workflow.py
Số liệu trên hình (kích thước dữ liệu gốc và sạch, số cột, số dòng bị bỏ, số biến quan trọng)
đọc từ reports/nhat_ky_lam_sach.csv và reports/bien_quan_trong.csv, không gõ tay.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "reports" / "nhat_ky_lam_sach.csv"
IMPORTANT = ROOT / "reports" / "bien_quan_trong.csv"
OUT = ROOT / "reports" / "figures" / "quy_trinh.png"

FONT = "DejaVu Sans"
INK, MUTED, ARROW = "#191919", "#555555", "#5f5f5f"
# Màu theo giai đoạn: (viền và số thứ tự, nền khối)
PHASES = {
    "Chuẩn bị dữ liệu": ("#257de0", "#eaf3fd"),
    "Phân tích thăm dò": ("#00a888", "#e3f6f1"),
    "Xây dựng mô hình": ("#e8692a", "#fdeee6"),
    "Đánh giá, triển khai": ("#c98a00", "#fdf4dc"),
}


def vn(x):
    """Số nguyên kiểu Việt Nam: dấu chấm ngăn hàng nghìn."""
    return f"{int(x):,}".replace(",", ".")


def load_numbers():
    log = pd.read_csv(LOG, encoding="utf-8-sig", dtype={"Bước": str})
    step = log.set_index("Bước")
    first = log.iloc[0]
    clean = step.loc["9b"]  # bước cuối trước khi mã hoá: kích thước clean.csv
    nums = {
        "raw": f"{vn(first['Dòng trước'])} × {vn(first['Cột trước'])}",
        "clean": f"{vn(clean['Dòng sau'])} × {vn(clean['Cột sau'])}",
        "empty_cols": int(step.loc["1", "Cột trước"] - step.loc["1", "Cột sau"]),
        "leak_cols": int(step.loc["2", "Cột trước"] - step.loc["2", "Cột sau"]),
    }
    if IMPORTANT.exists():
        imp = pd.read_csv(IMPORTANT, encoding="utf-8-sig")
        nums["n_keep"] = int((imp["Quyết định"] == "Giữ").sum())
    return nums


def steps(n):
    keep = f"chọn {n['n_keep']} biến quan trọng" if "n_keep" in n else "chọn biến quan trọng"
    return [
        ("Thu thập dữ liệu", ["Inside Airbnb, Bangkok", "bản 22/09/2026, CC BY 4.0", f"{n['raw']} (dòng × cột)"],
         "data/raw/", "Chuẩn bị dữ liệu"),
        ("Nạp và mô tả", ["kiểm SHA-256, kiểu dữ liệu,", "ô khuyết, phân phối giá,", "bảng mô tả cột"],
         "01_nap_va_mo_ta.ipynb", "Chuẩn bị dữ liệu"),
        ("Làm sạch", [f"bỏ {n['empty_cols']} cột rỗng, {n['leak_cols']} cột lộ nhãn;",
                      "đổi kiểu; bỏ dòng thiếu giá,",
                      "dòng trùng, giá ngoại lệ",
                      f"→ {n['clean']} (dòng × cột)"],
         "02_lam_sach.ipynb", "Chuẩn bị dữ liệu"),
        ("Phân tích thăm dò", ["EDA: phân phối, tương quan,", "kiểm định theo nhóm;", keep],
         "03_eda.ipynb", "Phân tích thăm dò"),
        ("Chia tập dữ liệu", ["tập huấn luyện 80%", "tập kiểm tra 20%"],
         "04_mo_hinh.ipynb", "Xây dựng mô hình"),
        ("Pipeline tiền xử lý", ["học trên tập huấn luyện:", "điền khuyết, chặn ngoại lệ,", "chuẩn hoá, mã hoá one-hot"],
         "04_mo_hinh.ipynb", "Xây dựng mô hình"),
        ("Bốn mô hình", ["cơ sở, hồi quy tuyến tính,", "đa thức + Ridge,", "rừng ngẫu nhiên;",
                         "kiểm chéo 5 lần + Grid search"],
         "04_mo_hinh.ipynb", "Xây dựng mô hình"),
        ("Đánh giá", ["trên tập kiểm tra: R², RMSE,", "MAE; tầm quan trọng biến;", "phân tích lỗi"],
         "05_danh_gia.ipynb", "Đánh giá, triển khai"),
        ("Demo dự đoán", ["nhập đặc điểm chỗ ở", "→ giá thuê một đêm (THB)"],
         "demo/", "Đánh giá, triển khai"),
    ]


def main():
    plt.rcParams["font.family"] = FONT
    items = steps(load_numbers())

    # Đơn vị toạ độ là inch: trục phủ kín hình, dễ canh khoảng cách
    W, H = 8.0, 6.75
    box_w, box_h = 2.36, 1.58
    gap_x, gap_y = 0.36, 0.5
    left, top = 0.16, H - 0.12
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    # Bố cục chữ S: hàng 1 trái → phải, hàng 2 phải → trái, hàng 3 trái → phải
    order = [(0, 0), (0, 1), (0, 2), (1, 2), (1, 1), (1, 0), (2, 0), (2, 1), (2, 2)]
    boxes, box_texts = [], []
    for (row, col), (title, lines, file, phase) in zip(order, items):
        x = left + col * (box_w + gap_x)
        y = top - (row + 1) * box_h - row * gap_y
        edge, fill = PHASES[phase]
        ax.add_patch(FancyBboxPatch((x, y), box_w, box_h, boxstyle="round,pad=0,rounding_size=0.1",
                                    fc=fill, ec=edge, lw=1.6))
        k = len(boxes) + 1
        ax.add_patch(Circle((x + 0.24, y + box_h - 0.24), 0.16, fc=edge, ec="none"))
        ax.text(x + 0.24, y + box_h - 0.245, str(k), ha="center", va="center", color="white",
                fontsize=11, fontweight="bold")
        texts = []
        texts.append(ax.text(x + 0.47, y + box_h - 0.24, title, ha="left", va="center", color=INK,
                fontsize=11, fontweight="bold"))
        line_h = 0.205
        for i, line in enumerate(lines):
            texts.append(ax.text(x + 0.13, y + box_h - 0.56 - i * line_h, line, ha="left", va="center",
                                 color=INK, fontsize=9.8))
        texts.append(ax.text(x + box_w - 0.12, y + 0.13, file, ha="right", va="bottom", color=MUTED,
                             fontsize=8.8, family="DejaVu Sans Mono"))
        boxes.append((x, y))
        box_texts.append(texts)

    # Kiểm chữ không tràn khỏi khối (sai thì dừng, không lưu hình hỏng)
    fig.canvas.draw()
    inv = ax.transData.inverted()
    for (x, y), texts in zip(boxes, box_texts):
        for t in texts:
            bb = t.get_window_extent().transformed(inv)
            assert x + 0.05 <= bb.x0 and bb.x1 <= x + box_w - 0.05 and y <= bb.y0 and bb.y1 <= y + box_h, \
                f"Chữ tràn khối: {t.get_text()!r}"

    def arrow(p0, p1, rad=0.0):
        ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=16, lw=1.8, color=ARROW,
                                     shrinkA=2, shrinkB=2, connectionstyle=f"arc3,rad={rad}"))

    for i in range(len(boxes) - 1):
        (x0, y0), (x1, y1) = boxes[i], boxes[i + 1]
        if abs(y0 - y1) < 1e-6:  # cùng hàng
            if x1 > x0:
                arrow((x0 + box_w, y0 + box_h / 2), (x1, y1 + box_h / 2))
            else:
                arrow((x0, y0 + box_h / 2), (x1 + box_w, y1 + box_h / 2))
        else:  # xuống hàng: mũi tên dọc ở mép ngoài
            arrow((x0 + box_w / 2, y0), (x1 + box_w / 2, y1 + box_h))

    # Chú giải giai đoạn
    lx, ly = left, 0.2
    for name, (edge, fill) in PHASES.items():
        ax.add_patch(FancyBboxPatch((lx, ly - 0.08), 0.26, 0.18, boxstyle="round,pad=0,rounding_size=0.04",
                                    fc=fill, ec=edge, lw=1.4))
        t = ax.text(lx + 0.34, ly + 0.01, name, ha="left", va="center", color=INK, fontsize=9.8)
        fig.canvas.draw()
        bb = t.get_window_extent().transformed(ax.transData.inverted())
        lx = bb.x1 + 0.32

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200, facecolor="white")
    plt.close(fig)
    print("Đã lưu", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
