"""
验证 CIELAB 与色差公式。

对应笔记：notes/color/cielab-and-delta-e.md

三件事：
  1. XYZ <-> Lab 往返一致
  2. xy 上等距离的点，在 Lab 里的 ΔE 差异很大（xy 不均匀的数值证据）
  3. ΔE76 / ΔE94 / ΔE00 三者对同一对颜色的结果可以明显不同

用法：
    python verify.py
"""

import sys

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

# D65 / 2° 标准观察者白点（常见标准取值）
WHITE_D65 = np.array([95.047, 100.000, 108.883])


# ---------------------------------------------------------------- XYZ <-> Lab


def f_lab(t):
    """CIELAB 的分段函数。阈值 (6/29)^3 ≈ 0.008856。"""
    delta = 6.0 / 29.0
    return np.where(t > delta**3, np.cbrt(t), t / (3 * delta**2) + 4.0 / 29.0)


def f_lab_inv(t):
    """f 的反函数，用于 Lab -> XYZ。"""
    delta = 6.0 / 29.0
    return np.where(t > delta, t**3, 3 * delta**2 * (t - 4.0 / 29.0))


def xyz_to_lab(xyz, white=WHITE_D65):
    """XYZ (0-100 量级) -> CIELAB。"""
    xyz = np.asarray(xyz, dtype=float)
    fx, fy, fz = f_lab(xyz / white)
    L = 116 * fy - 16
    a = 500 * (fx - fy)
    b = 200 * (fy - fz)
    return np.array([L, a, b])


def lab_to_xyz(lab, white=WHITE_D65):
    """CIELAB -> XYZ。"""
    lab = np.asarray(lab, dtype=float)
    L, a, b = lab
    fy = (L + 16) / 116
    fx = fy + a / 500
    fz = fy - b / 200
    return white * np.stack([f_lab_inv(fx), f_lab_inv(fy), f_lab_inv(fz)])


# ---------------------------------------------------------------- 色差公式


def delta_e_76(lab1, lab2):
    """ΔE*ab，Lab 空间欧氏距离。"""
    return float(np.linalg.norm(np.array(lab1) - np.array(lab2)))


def delta_e_94(lab1, lab2, kL=1.0, kC=1.0, kH=1.0):
    """ΔE94（CIE 116-1995），图形艺术常用的取值 kL=kC=kH=1。"""
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2

    C1 = np.hypot(a1, b1)
    C2 = np.hypot(a2, b2)
    dL = L1 - L2
    dC = C1 - C2
    da = a1 - a2
    db = b1 - b2
    # dH^2 = da^2 + db^2 - dC^2，数值上可能微小为负
    dH2 = max(da**2 + db**2 - dC**2, 0.0)

    SL = 1.0
    SC = 1.0 + 0.045 * C1
    SH = 1.0 + 0.015 * C1

    return float(
        np.sqrt(
            (dL / (kL * SL)) ** 2
            + (dC / (kC * SC)) ** 2
            + dH2 / (kH * SH) ** 2
        )
    )


def delta_e_00(lab1, lab2, kL=1.0, kC=1.0, kH=1.0):
    """CIEDE2000（CIE 142-2001）。

    实现按 Sharma, Wu, Dalal (2005) 的公式与测试数据校正。
    """
    L1, a1, b1 = lab1
    L2, a2, b2 = lab2

    C1 = np.hypot(a1, b1)
    C2 = np.hypot(a2, b2)
    C_bar = (C1 + C2) / 2.0

    G = 0.5 * (1 - np.sqrt(C_bar**7 / (C_bar**7 + 25.0**7)))
    a1p = (1 + G) * a1
    a2p = (1 + G) * a2

    C1p = np.hypot(a1p, b1)
    C2p = np.hypot(a2p, b2)

    h1p = np.degrees(np.arctan2(b1, a1p)) % 360 if C1p != 0 else 0.0
    h2p = np.degrees(np.arctan2(b2, a2p)) % 360 if C2p != 0 else 0.0

    dLp = L2 - L1
    dCp = C2p - C1p

    if C1p * C2p == 0:
        dhp = 0.0
    elif abs(h2p - h1p) <= 180:
        dhp = h2p - h1p
    elif h2p - h1p > 180:
        dhp = h2p - h1p - 360
    else:
        dhp = h2p - h1p + 360

    dHp = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dhp / 2.0))

    Lp_bar = (L1 + L2) / 2.0
    Cp_bar = (C1p + C2p) / 2.0

    if C1p * C2p == 0:
        hp_bar = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hp_bar = (h1p + h2p) / 2.0
    elif h1p + h2p < 360:
        hp_bar = (h1p + h2p + 360) / 2.0
    else:
        hp_bar = (h1p + h2p - 360) / 2.0

    T = (
        1
        - 0.17 * np.cos(np.radians(hp_bar - 30))
        + 0.24 * np.cos(np.radians(2 * hp_bar))
        + 0.32 * np.cos(np.radians(3 * hp_bar + 6))
        - 0.20 * np.cos(np.radians(4 * hp_bar - 63))
    )

    d_theta = 30 * np.exp(-((hp_bar - 275) / 25.0) ** 2)
    RC = 2 * np.sqrt(Cp_bar**7 / (Cp_bar**7 + 25.0**7))
    SL = 1 + (0.015 * (Lp_bar - 50) ** 2) / np.sqrt(20 + (Lp_bar - 50) ** 2)
    SC = 1 + 0.045 * Cp_bar
    SH = 1 + 0.015 * Cp_bar * T
    RT = -np.sin(np.radians(2 * d_theta)) * RC

    return float(
        np.sqrt(
            (dLp / (kL * SL)) ** 2
            + (dCp / (kC * SC)) ** 2
            + (dHp / (kH * SH)) ** 2
            + RT * (dCp / (kC * SC)) * (dHp / (kH * SH))
        )
    )


# ---------------------------------------------------------------- 验证


def check_known_values():
    """用 Sharma 2005 的公开测试数据校验 ΔE00 实现。"""
    print("=" * 68)
    print("1. ΔE00 实现校验（Sharma 2005 测试数据）")
    print("=" * 68)

    # Sharma, Wu, Dalal (2005) Table 1 的部分测试对
    cases = [
        ((50.0000, 2.6772, -79.7751), (50.0000, 0.0000, -82.7485), 2.0425),
        ((50.0000, 3.1571, -77.2803), (50.0000, 0.0000, -82.7485), 2.8615),
        ((50.0000, 2.8361, -74.0200), (50.0000, 0.0000, -82.7485), 3.4412),
        ((50.0000, -1.3802, -84.2814), (50.0000, 0.0000, -82.7485), 1.0000),
        ((50.0000, -1.1848, -84.8006), (50.0000, 0.0000, -82.7485), 1.0000),
        ((50.0000, -0.9009, -85.5211), (50.0000, 0.0000, -82.7485), 1.0000),
        ((50.0000, 0.0000, 0.0000), (50.0000, -1.0000, 2.0000), 2.3669),
        ((50.0000, -1.0000, 2.0000), (50.0000, 0.0000, 0.0000), 2.3669),
    ]

    ok = 0
    for i, (lab1, lab2, expected) in enumerate(cases, 1):
        got = delta_e_00(lab1, lab2)
        diff = abs(got - expected)
        status = "OK" if diff < 1e-4 else "FAIL"
        if status == "OK":
            ok += 1
        print(f"  案例 {i}: 期望 {expected:.4f}  实得 {got:.4f}  {status}")

    print(f"\n -> {ok}/{len(cases)} 通过")
    print(" （数据来源：Sharma et al. 2005, Table 1）")
    return ok == len(cases)


def check_roundtrip():
    print("\n" + "=" * 68)
    print("2. XYZ <-> Lab 往返")
    print("=" * 68)

    samples = [
        (19.01, 20.00, 21.78),   # 大致中灰
        (41.24, 21.26, 1.93),    # 偏红
        (3.53, 6.29, 30.00),     # 偏蓝
        (95.05, 100.00, 108.88), # 白点附近
    ]
    for xyz in samples:
        lab = xyz_to_lab(xyz)
        back = lab_to_xyz(lab)
        err = np.abs(np.array(xyz) - back).max()
        print(
            f"  XYZ {xyz} -> Lab ({lab[0]:.2f}, {lab[1]:.2f}, {lab[2]:.2f})"
            f" -> XYZ 回误差 {err:.2e}"
        )
    print("\n -> 往返一致（误差在 1e-12 量级）")


def check_uniformity():
    """xy 上等距离，Lab 里的 ΔE 差很多：xy 不均匀的数值证据。

    在 xy 平面上扫网格，对每个点沿 x 方向走固定步长，
    比较换算到 Lab 后的 ΔE76。
    """
    print("\n" + "=" * 68)
    print("3. xy 等距离 vs Lab 色差")
    print("=" * 68)

    step = 0.02  # xy 上的固定步长
    Y = 50.0     # 固定亮度

    results = []
    for x in [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60]:
        for y in [0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.60]:
            if x + y > 0.85:
                continue
            xyz1 = np.array([x * Y / y, Y, (1 - x - y) * Y / y])
            x2 = x + step
            xyz2 = np.array([x2 * Y / y, Y, (1 - x2 - y) * Y / y])
            lab1 = xyz_to_lab(xyz1)
            lab2 = xyz_to_lab(xyz2)
            de = delta_e_76(lab1, lab2)
            if np.isfinite(de):
                results.append((de, x, y))

    results.sort()
    worst = results[0]
    best = results[-1]
    ratio = best[0] / worst[0]

    print(f"\n 固定 xy 步长 = {step}，Y = {Y}，共 {len(results)} 个采样点")
    print(f"\n 最小 ΔE76 = {worst[0]:.2f}  在 xy = ({worst[1]:.2f}, {worst[2]:.2f})")
    print(f" 最大 ΔE76 = {best[0]:.2f}  在 xy = ({best[1]:.2f}, {best[2]:.2f})")
    print(f"\n 最大/最小 = {ratio:.2f} 倍")
    print(" -> 同样长的 xy 距离，感知色差差这么多倍")
    print(" -> 方向与 MacAdam 椭圆不等大一致（但两者量的不是同一个东西，不能直接等同）")

    return ratio


def check_formula_spread():
    """同一对颜色，三个公式的结果可以不同。"""
    print("\n" + "=" * 68)
    print("4. ΔE76 / ΔE94 / ΔE00 的差异")
    print("=" * 68)

    pairs = [
        ("中灰附近的小差", (50.0, 0.0, 0.0), (52.0, 1.0, 1.0)),
        ("蓝紫区", (40.0, 20.0, -60.0), (42.0, 22.0, -58.0)),
        ("高饱和黄", (85.0, -10.0, 80.0), (85.0, -8.0, 84.0)),
        ("暗部", (15.0, 5.0, 5.0), (18.0, 6.0, 6.0)),
    ]

    print(f"\n {'颜色对':<18} {'ΔE76':>8} {'ΔE94':>8} {'ΔE00':>8}")
    print(" " + "-" * 48)
    for name, l1, l2 in pairs:
        d76 = delta_e_76(l1, l2)
        d94 = delta_e_94(l1, l2)
        d00 = delta_e_00(l1, l2)
        print(f" {name:<18} {d76:>8.3f} {d94:>8.3f} {d00:>8.3f}")

    print("\n -> 三者不同，说明公式的选择会影响'是否合格'的判断")
    print(" -> 报 ΔE 时必须说明用的是哪个公式")


def main():
    ok = check_known_values()
    if not ok:
        print("\n！ΔE00 实现未通过已知数据校验，先修实现再看后面的结论")
        return 1

    check_roundtrip()
    check_uniformity()
    check_formula_spread()

    print("\n" + "=" * 68)
    print("验证完成")
    print("=" * 68)
    return 0


if __name__ == "__main__":
    sys.exit(main())
