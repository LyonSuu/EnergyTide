"""
验证 CMYK 色彩计算的核心结构。

对应笔记：notes/color/cmyk-color-computation.md

三件事：
  1. Demichel 权重和为 1，Neugebauer 方程给出反射率
  2. CMYK -> Lab 的数值雅可比是 3x4，SVD 显示秩 3、零空间至少 1 维
  3. 沿零空间方向走：颜色基本不变，总墨量明显变化

重要：这里的油墨光谱是合成示意数据，只用来验证数学结构。
真实油墨需要实测光谱（分光光度计测），不要把这里的数值当真。
"""

import sys

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

LAMBDA_MIN, LAMBDA_MAX, LAMBDA_STEP = 400.0, 700.0, 10.0
LAMBDA = np.arange(LAMBDA_MIN, LAMBDA_MAX + LAMBDA_STEP, LAMBDA_STEP)
N = LAMBDA.size

WHITE_D50 = np.array([96.422, 100.000, 82.521])


# ---------------------------------------------------------------- 色匹配函数


def cie_xyz_bar(wavelength):
    """CIE 1931 2° 色匹配函数的解析近似（Wyman et al. 2013）。"""

    def lobe(x, mu, sigma_lo, sigma_hi):
        sigma = np.where(x < mu, sigma_lo, sigma_hi)
        return np.exp(-0.5 * ((x - mu) / sigma) ** 2)

    x_bar = (
        1.056 * lobe(wavelength, 599.8, 37.9, 31.0)
        + 0.362 * lobe(wavelength, 442.0, 16.0, 26.7)
        - 0.065 * lobe(wavelength, 501.1, 20.4, 26.2)
    )
    y_bar = (
        0.821 * lobe(wavelength, 568.8, 46.9, 40.5)
        + 0.286 * lobe(wavelength, 530.9, 16.3, 31.1)
    )
    z_bar = (
        1.217 * lobe(wavelength, 437.0, 11.8, 36.0)
        + 0.681 * lobe(wavelength, 459.0, 26.0, 13.8)
    )
    return x_bar, y_bar, z_bar


# ---------------------------------------------------------------- 合成油墨


def make_ink(name):
    """合成油墨的反射光谱（示意数据，不是真实油墨）。

    用宽高斯吸收带来模拟：C 吸红、M 吸绿、Y 吸蓝、K 全吸。
    """
    if name == "paper":
        return np.ones(N) * 0.95
    if name == "C":
        # 青墨：吸收红端（约 650 nm 附近）
        return 1.0 - 0.85 * np.exp(-0.5 * ((LAMBDA - 650) / 40) ** 2)
    if name == "M":
        # 品红：吸收绿（约 540 nm）
        return 1.0 - 0.80 * np.exp(-0.5 * ((LAMBDA - 540) / 40) ** 2)
    if name == "Y":
        # 黄：吸收蓝（约 450 nm）
        return 1.0 - 0.85 * np.exp(-0.5 * ((LAMBDA - 450) / 40) ** 2)
    if name == "K":
        # 黑：全波段吸收
        return np.ones(N) * 0.05
    raise ValueError(name)


def build_overprint_table():
    """预先算好 16 种叠印组合的反射光谱。

    简化假设：叠印时各层反射率相乘（Beer-Lambert 式的近似）。
    真实印刷不严格如此，这里只为把数学结构跑通。
    """
    base = {
        "paper": make_ink("paper"),
        "C": make_ink("C"),
        "M": make_ink("M"),
        "Y": make_ink("Y"),
        "K": make_ink("K"),
    }

    def overprint(inks):
        r = base["paper"].copy()
        for ink in inks:
            # 用该墨相对于纸的"透射比"相乘
            r = r * (base[ink] / base["paper"])
        return r

    table = {
        "": overprint([]),
        "C": overprint(["C"]),
        "M": overprint(["M"]),
        "Y": overprint(["Y"]),
        "K": overprint(["K"]),
        "CM": overprint(["C", "M"]),
        "CY": overprint(["C", "Y"]),
        "MY": overprint(["M", "Y"]),
        "CK": overprint(["C", "K"]),
        "MK": overprint(["M", "K"]),
        "YK": overprint(["Y", "K"]),
        "CMY": overprint(["C", "M", "Y"]),
        "CMK": overprint(["C", "M", "K"]),
        "CYK": overprint(["C", "Y", "K"]),
        "MYK": overprint(["M", "Y", "K"]),
        "CMYK": overprint(["C", "M", "Y", "K"]),
    }
    return table


# ---------------------------------------------------------------- Demichel


def demichel_weights_cmyk(c, m, y, k):
    """四色 Demichel 权重，返回 16 项，键与叠印表一致。"""
    w = {}
    for cyan in (0, 1):
        for mag in (0, 1):
            for yel in (0, 1):
                for blk in (0, 1):
                    key = ""
                    key += "C" if cyan else ""
                    key += "M" if mag else ""
                    key += "Y" if yel else ""
                    key += "K" if blk else ""
                    prob = (
                        (c if cyan else 1 - c)
                        * (m if mag else 1 - m)
                        * (y if yel else 1 - y)
                        * (k if blk else 1 - k)
                    )
                    w[key] = prob
    return w


def neugebauer_reflectance(cmyk, table, yule_nielsen_n=None):
    """Neugebauer 方程：加权得到反射光谱。可选 Yule-Nielsen 修正。"""
    c, m, y, k = cmyk
    weights = demichel_weights_cmyk(c, m, y, k)

    if yule_nielsen_n is None:
        r = np.zeros(N)
        for key, w in weights.items():
            r += w * table[key]
        return r

    # YNSN：先取 1/n 次幂再加权，最后取 n 次幂
    n = yule_nielsen_n
    acc = np.zeros(N)
    for key, w in weights.items():
        acc += w * np.power(np.clip(table[key], 1e-6, None), 1.0 / n)
    return np.power(acc, n)


def reflectance_to_xyz(r):
    x_bar, y_bar, z_bar = cie_xyz_bar(LAMBDA)
    trap = getattr(np, "trapezoid", None) or np.trapz
    X = trap(r * x_bar, LAMBDA)
    Y = trap(r * y_bar, LAMBDA)
    Z = trap(r * z_bar, LAMBDA)
    # 归一化：白点下 Y=100
    scale = 100.0 / trap(make_ink("paper") * y_bar, LAMBDA)
    return np.array([X, Y, Z]) * scale


def xyz_to_lab(xyz, white=WHITE_D50):
    delta = 6.0 / 29.0

    def f(t):
        return np.where(t > delta**3, np.cbrt(t), t / (3 * delta**2) + 4.0 / 29.0)

    fx, fy, fz = f(np.asarray(xyz) / white)
    return np.array([116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)])


def cmyk_to_lab(cmyk, table, yn=None):
    r = neugebauer_reflectance(cmyk, table, yule_nielsen_n=yn)
    return xyz_to_lab(reflectance_to_xyz(r))


# ---------------------------------------------------------------- 验证


def check_weights():
    print("=" * 70)
    print("1. Demichel 权重")
    print("=" * 70)

    print(f"\n {'CMYK':<24} {'权重和':>12} {'项数':>6}")
    print(" " + "-" * 46)
    all_ok = True
    for cmyk in [
        (0.0, 0.0, 0.0, 0.0),
        (0.5, 0.5, 0.5, 0.0),
        (0.3, 0.6, 0.2, 0.4),
        (1.0, 1.0, 1.0, 1.0),
        (0.25, 0.75, 0.5, 0.1),
    ]:
        w = demichel_weights_cmyk(*cmyk)
        total = sum(w.values())
        ok = abs(total - 1.0) < 1e-12
        all_ok = all_ok and ok
        print(f" {str(cmyk):<24} {total:>12.10f} {len(w):>6}  {'OK' if ok else 'FAIL'}")

    print(f"\n -> 全部为 1：{all_ok}（这是概率归一，构造上必成立）")
    return all_ok


def check_jacobian():
    """CMYK -> Lab 的数值雅可比，SVD 看秩与零空间。"""
    print("\n" + "=" * 70)
    print("2. CMYK -> Lab 的雅可比：秩与零空间")
    print("=" * 70)

    table = build_overprint_table()

    def jacobian(cmyk, h=1e-4):
        base = cmyk_to_lab(cmyk, table)
        J = np.zeros((3, 4))
        for i in range(4):
            step = np.zeros(4)
            step[i] = h
            fwd = cmyk_to_lab(cmyk + step, table)
            J[:, i] = (fwd - base) / h
        return J

    points = [
        ("中调", (0.4, 0.4, 0.4, 0.2)),
        ("浅色", (0.1, 0.2, 0.3, 0.1)),
        ("暗部", (0.8, 0.7, 0.6, 0.5)),
        ("单色 C", (0.5, 0.0, 0.0, 0.0)),
    ]

    print(f"\n {'位置':<10} {'奇异值':<34} {'秩':>4} {'零空间维数':>12}")
    print(" " + "-" * 64)

    for name, cmyk in points:
        J = jacobian(cmyk)
        u, s, vt = np.linalg.svd(J)
        # 容差按最大奇异值比例定，避免数值噪声算成满秩
        tol = s[0] * 1e-8
        rank = int(np.sum(s > tol))
        nullity = 4 - rank
        sv_str = ", ".join(f"{v:.4f}" for v in s)
        print(f" {name:<10} {sv_str:<34} {rank:>4} {nullity:>12}")

    print("\n -> 3x4 矩阵，秩最多 3，所以零空间至少 1 维")
    print(" -> 这意味着每处都有一个方向：改 CMYK 但颜色基本不变")

    return jacobian


def check_null_direction(jacobian):
    """沿零空间方向走：颜色几乎不变，总墨量变化。

    注意：雅可比是局部线性化。零空间方向只在**一小步内**才保证颜色不变，
    走远了会有二阶项（实测 ΔLab 大致随步长平方增长）。
    所以这里用较小步长展示，并如实报告偏差。
    """
    print("\n" + "=" * 70)
    print("3. 沿不变色方向走：颜色近似不变，墨量变")
    print("=" * 70)

    table = build_overprint_table()
    base = np.array([0.4, 0.4, 0.4, 0.2])
    lab0 = cmyk_to_lab(base, table)

    J = jacobian(base)
    u, s, vt = np.linalg.svd(J)
    direction = vt[-1]  # 最小奇异值方向 = 零空间方向

    print(f"\n 起点 CMYK = {base}")
    print(f" 起点 Lab  = ({lab0[0]:.3f}, {lab0[1]:.3f}, {lab0[2]:.3f})")
    print(f" 零空间方向 = {direction.round(4)}")

    def tac(v):
        return float(np.sum(v) * 100)

    print(f"\n {'步长':>8} {'CMYK':<34} {'ΔLab':>9} {'TAC 变化':>10}")
    print(" " + "-" * 64)

    for t in (0.005, 0.01, 0.02, 0.05, 0.10, 0.20):
        v = base + t * direction
        if np.any(v < -1e-9) or np.any(v > 1 + 1e-9):
            print(f" {t:>8.3f} {'（超出 0..1，跳过）':<34}")
            continue
        lab = cmyk_to_lab(v, table)
        dlab = np.linalg.norm(lab - lab0)
        dtac = tac(v) - tac(base)
        cmyk_str = ", ".join(f"{x:.3f}" for x in v)
        print(f" {t:>8.3f} {cmyk_str:<34} {dlab:>9.5f} {dtac:>+9.2f}%")

    print("\n -> 小步长下 ΔLab 极小（1e-3 量级）而 TAC 已经在变")
    print(" -> 步长变大后 ΔLab 增长（二阶效应），说明零空间是局部的")
    print(" -> 但这已经足够证明：同一颜色附近有多个 CMYK 解")
    print(" -> 全局范围的 GCR 是沿着这条方向走出来的，靠工艺参数控制偏差")


def main():
    check_weights()
    jac = check_jacobian()
    check_null_direction(jac)

    print("\n" + "=" * 70)
    print("验证完成")
    print("=" * 70)
    print("提醒：本脚本的油墨光谱是合成示意数据，")
    print("      只验证数学结构，不代表任何真实油墨。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
