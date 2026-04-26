"""
Generate 4 X thread figures for the Brooks PA failure thread.
Output: 1080×1080 PNG, dark theme, Chinese-friendly.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import os

# Locate a CJK font (prefer Sans, fall back to Serif we know exists)
CJK_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
]
font_path = next((p for p in CJK_CANDIDATES if os.path.exists(p)), CJK_CANDIDATES[-1])
font_manager.fontManager.addfont(font_path)
font_name = font_manager.FontProperties(fname=font_path).get_name()
plt.rcParams["font.family"] = font_name
plt.rcParams["axes.unicode_minus"] = False

BG       = "#0d1117"   # X dark bg
FG       = "#e6edf3"   # white-ish
GREEN    = "#22c55e"
RED      = "#ef4444"
GREY     = "#6b7280"
ACCENT   = "#f59e0b"

OUTDIR = os.path.abspath(os.path.dirname(__file__))


def base_fig():
    fig, ax = plt.subplots(figsize=(10.8, 10.8), dpi=100)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_color(GREY)
    ax.tick_params(colors=FG, labelsize=18)
    return fig, ax


def save(fig, name):
    os.makedirs(OUTDIR, exist_ok=True)
    out = os.path.join(OUTDIR, name)
    fig.savefig(out, facecolor=BG, bbox_inches="tight", dpi=110)
    plt.close(fig)
    print(f"[+] {out}")


# =================== Fig 1: V6/V7/V9.5 演化 ===================
def fig1_evolution():
    fig, ax = base_fig()
    labels = ["V6\n2 个入场形态", "V7\n3 个入场形态", "V9.5\n25 个入场形态"]
    vals = [45, 60, -88]
    colors = [GREEN, GREEN, RED]
    bars = ax.bar(labels, vals, color=colors, edgecolor=FG, linewidth=2, width=0.55)

    for b, v in zip(bars, vals):
        y = v + (4 if v >= 0 else -10)
        ax.text(b.get_x() + b.get_width() / 2, y,
                f"{v:+d}%", ha="center", va="bottom" if v >= 0 else "top",
                color=FG, fontsize=44, fontweight="bold")

    ax.set_ylim(-115, 90)
    ax.axhline(0, color=GREY, lw=1.2)
    ax.set_title("BTC/USDT 360 天回测  ·  加越多越差", color=FG, fontsize=30, pad=30, fontweight="bold")
    ax.set_ylabel("总盈亏 %", color=FG, fontsize=20)
    ax.set_yticks([-100, -50, 0, 50])
    ax.set_yticklabels(["-100%", "-50%", "0", "+50%"])

    fig.text(0.5, 0.02, "Brooks PA  ·  V6 → V9.5 演化", ha="center", color=GREY, fontsize=16)
    save(fig, "01_evolution.png")


# =================== Fig 2: Fee 杀手 ===================
def fig2_fee_killer():
    fig, ax = base_fig()
    labels = ["不带手续费", "加 0.04% maker\n+ 0.01% slip"]
    vals = [60.7, -59.1]
    colors = [GREEN, RED]
    bars = ax.bar(labels, vals, color=colors, edgecolor=FG, linewidth=2, width=0.5)

    for b, v in zip(bars, vals):
        y = v + (4 if v >= 0 else -10)
        ax.text(b.get_x() + b.get_width() / 2, y,
                f"{v:+.1f}%", ha="center", va="bottom" if v >= 0 else "top",
                color=FG, fontsize=52, fontweight="bold")

    ax.set_ylim(-90, 90)
    ax.axhline(0, color=GREY, lw=1.2)
    ax.set_title("V7 系统  ·  同策略同数据  ·  fee 决定生死", color=FG, fontsize=28, pad=30, fontweight="bold")
    ax.set_ylabel("360 天回测 P&L %", color=FG, fontsize=20)
    ax.set_yticks([-50, 0, 50])
    ax.set_yticklabels(["-50%", "0", "+50%"])

    fig.text(0.5, 0.02, "0.10% 来回成本  =  120 个百分点的差距", ha="center", color=ACCENT, fontsize=18, fontweight="bold")
    save(fig, "02_fee_killer.png")


# =================== Fig 3: 过拟合曲线 ===================
def fig3_overfitting():
    fig, ax = base_fig()
    xs = ["30 天", "180 天", "360 天", "2 年"]
    ys = [-2.3, -22.6, -88.0, -210.8]

    ax.plot(xs, ys, color=RED, lw=4, marker="o", markersize=18, markerfacecolor=RED, markeredgecolor=FG, markeredgewidth=2)
    for x, y in zip(xs, ys):
        ax.annotate(f"{y:+.1f}%", xy=(x, y), xytext=(0, -28), textcoords="offset points",
                    ha="center", color=FG, fontsize=24, fontweight="bold")

    ax.axhline(0, color=GREY, lw=1.2, ls="--")
    ax.set_ylim(-240, 30)
    ax.set_title("V9.5 过拟合曲线  ·  样本越大、亏得越狠", color=FG, fontsize=28, pad=30, fontweight="bold")
    ax.set_ylabel("BTC/USDT 总盈亏 %", color=FG, fontsize=20)
    ax.set_xlabel("回测样本长度", color=FG, fontsize=20)
    ax.set_yticks([0, -50, -100, -150, -200])
    ax.set_yticklabels(["0", "-50%", "-100%", "-150%", "-200%"])

    fig.text(0.5, 0.02, "教科书级过拟合  ·  不是行情不对，是策略没赚钱机器", ha="center", color=ACCENT, fontsize=16, fontweight="bold")
    save(fig, "03_overfitting.png")


# =================== Fig 4: 楔形反转 V7 vs V9.5 ===================
def fig4_wedge_compare():
    fig, ax = base_fig()
    ax.axis("off")

    title = "同一个「楔形反转」  ·  两个版本的命运"
    fig.text(0.5, 0.92, title, ha="center", color=FG, fontsize=30, fontweight="bold")

    rows = [
        ("",                "V7  ·  360 天",   "V9.5  ·  2 年"),
        ("触发次数",         "106 次",           "1 次"),
        ("胜率",             "33%",              "0%"),
        ("总盈亏",           "+1143 USDT",       "−20 USDT"),
        ("结论",             "形态有效",     "几乎不触发"),
    ]
    cols = [0.20, 0.50, 0.78]
    y0 = 0.78
    dy = 0.13

    for i, row in enumerate(rows):
        y = y0 - i * dy
        if i == 0:
            for x, txt in zip(cols, row):
                fig.text(x, y, txt, ha="center", color=GREY, fontsize=22, fontweight="bold")
        else:
            color_v7 = GREEN if i in (1, 2, 3, 4) else FG
            color_v9 = RED   if i in (1, 2, 3, 4) else FG
            fig.text(cols[0], y, row[0], ha="center", color=FG, fontsize=22)
            fig.text(cols[1], y, row[1], ha="center", color=color_v7, fontsize=26, fontweight="bold")
            fig.text(cols[2], y, row[2], ha="center", color=color_v9, fontsize=26, fontweight="bold")

    fig.text(0.5, 0.07, "所谓的「金标准」只是某段窄数据的偶然", ha="center", color=ACCENT, fontsize=18, fontweight="bold")
    fig.text(0.5, 0.03, "真正的赚钱机器应该跨区间稳定", ha="center", color=GREY, fontsize=14)
    save(fig, "04_wedge_compare.png")


if __name__ == "__main__":
    fig1_evolution()
    fig2_fee_killer()
    fig3_overfitting()
    fig4_wedge_compare()
    print("\n[done] 4 PNGs in", OUTDIR)
