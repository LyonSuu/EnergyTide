"""
验证 sRGB 传递函数与 8 位量化的代价。

对应笔记：notes/color/srgb-and-quantization.md

三件事：
  1. 精确 sRGB 传递函数 vs gamma 2.2 近似，量化差异
  2. 8 位编码各段的相对亮度步长，看暗部为什么容易出色带
  3. sRGB 色域三角形与常见颜色的内外判定

用法：
    python verify.py
"""

import sys

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

# IEC 61966-2-1 的常数
LIN_THRESH = 0.0031308       # 线性域分界
ENC_THRESH = 0.04045         # 编码域分界
SLOPE = 12.92
ALPHA = 1.055
BETA = 0.055
GAMMA = 2.4

# sRGB 原色与白点（CIE 1931 2° xy）
PRIMARIES = {
    "R": (0.6400, 0.3300),
    "G": (0.3000, 0.6000),
    "B": (0.1500, 0.0600),
}
WHITE_XY = (0.3127, 0.3290)


# ---------------------------------------------------------------- 传递函数


def linear_to_srgb_exact(L):
    """精确 sRGB 正向变换：线性 -> 编码，范围 0..1。"""
    L = np.asarray(L, dtype=float)
    return np.where(
        L <= LIN_THRESH,
        SLOPE * L,
        ALPHA * np.power(np.clip(L, 0, None), 1.0 / GAMMA) - BETA,
    )


def srgb_to_linear_exact(C):
    """精确 sRGB 反向变换：编码 -> 线性，范围 0..1。"""
    C = np.asarray(C, dtype=float)
    return np.where(
        C <= ENC_THRESH,
        C / SLOPE,
        np.power((C + BETA) / ALPHA, GAMMA),
    )


def linear_to_srgb_gamma22(L):
    """常见的 gamma 2.2 近似（纯幂函数）。"""
    L = np.asarray(L, dtype=float)
    return np.power(np.clip(L, 0, None), 1.0 / 2.2)


def check_transfer_function():
    """对比精确式与 gamma 2.2 近似。"""
    print("=" * 70)
    print("1. 精确 sRGB 传递函数 vs gamma 2.2 近似")
    print("=" * 70)

    L = np.linspace(0, 1, 10001)
    exact = linear_to_srgb_exact(L)
    approx = linear_to_srgb_gamma22(L)

    diff = np.abs(exact - approx)
    max_diff = diff.max()
    max_idx = int(np.argmax(diff))

    print(f"\n 线性域采样 {L.size} 点，范围 0..1")
    print(f" 最大绝对差 = {max_diff:.6f}  （在 L = {L[max_idx]:.4f} 处）")
    print(f" 对应 8 位编码差 ≈ {max_diff * 255:.2f} 级")

    # 分区间看差异
    print("\n 分区间看（编码值 0..255）：")
    print(f" {'编码范围':<12} {'最大绝对差':>12} {'约合级数':>10}")
    print(" " + "-" * 38)
    for lo, hi in [(0, 32), (32, 96), (96, 160), (160, 256)]:
        mask = (exact * 255 >= lo) & (exact * 255 < hi)
        if mask.any():
            d = diff[mask].max()
            print(f" {f'{lo}-{hi}':<12} {d:>12.6f} {d*255:>10.2f}")

    print("\n -> 2.2 只是近似，暗部误差最明显")
    print(" -> 做色彩计算时必须用分段精确式")

    # 往返一致性检查
    back = srgb_to_linear_exact(exact)
    rt_err = np.abs(back - L).max()
    print(f"\n 精确式往返最大误差 = {rt_err:.2e}")

    return max_diff


def check_quantization():
    """8 位编码各段的相对亮度步长。"""
    print("\n" + "=" * 70)
    print("2. 8 位量化：各段的相对亮度步长")
    print("=" * 70)

    codes = np.arange(256)
    linear = srgb_to_linear_exact(codes / 255.0)

    # 每个编码级之间的线性亮度差
    steps = np.diff(linear)

    bands = [
        ("0-8", 0, 8),
        ("8-32", 8, 32),
        ("32-96", 32, 96),
        ("96-160", 96, 160),
        ("160-224", 160, 224),
        ("224-255", 224, 255),
    ]

    print(f"\n {'编码区间':<12} {'线性亮度范围':<28} {'平均绝对步长':>14}")
    print(" " + "-" * 58)
    for label, lo, hi in bands:
        seg = steps[lo:hi]
        print(
            f" {label:<12} {f'{linear[lo]:.6f} – {linear[hi]:.6f}':<28}"
            f" {seg.mean():>14.8f}"
        )

    # 相对步长的正确算法：步长 / 该段代表亮度（避免除以 0）
    print(f"\n {'编码区间':<12} {'相对步长（步长/中点亮度）':>28}")
    print(" " + "-" * 44)
    for label, lo, hi in bands:
        mid = (linear[lo] + linear[hi]) / 2.0
        if mid <= 1e-9:
            print(f" {label:<12} {'（含 0，相对值无意义）':>28}")
            continue
        rel = steps[lo:hi].mean() / mid
        print(f" {label:<12} {rel*100:>26.2f}%")

    # 具体看几处，用绝对差而不是倍数，避免除以近零
    print("\n 几个具体跳跃（绝对线性亮度差）：")
    for c in (0, 1, 15, 127, 254):
        print(f" 编码 {c:>3} -> {c+1:>3} : {steps[c]:.8f}")
    print("\n 编码 0 的线性亮度本来就是 0，所以「倍数」没有意义；")
    print(" 有意义的是绝对差：0→1 与 1→2 的差相同（都走线性段），")
    print(" 但这段的差相对于该处亮度占比最大——暗部一步跳掉 25% 的亮度。")

    print("\n -> 暗部相邻编码的绝对步长与亮部同量级，但相对亮度占比大得多")
    print(" -> 这就是暗部渐变容易出色带的量化根源")

    return steps


def xy_to_xyz(x, y, Y=1.0):
    if y == 0:
        return None
    return np.array([x * Y / y, Y, (1 - x - y) * Y / y])


def check_gamut():
    """sRGB 色域三角形与常见颜色的内外判定。"""
    print("\n" + "=" * 70)
    print("3. sRGB 色域三角形")
    print("=" * 70)

    r = np.array(PRIMARIES["R"])
    g = np.array(PRIMARIES["G"])
    b = np.array(PRIMARIES["B"])

    print(f"\n 原色坐标：R {r}  G {g}  B {b}")
    print(f" 白点 D65：{WHITE_XY}")

    def barycentric(p):
        """把 xy 点表示成三角形重心坐标，全非负则在内部。"""
        mat = np.array([r - b, g - b]).T
        try:
            uv = np.linalg.solve(mat, p - b)
        except np.linalg.LinAlgError:
            return None
        u, v = uv
        w = 1 - u - v
        return np.array([u, v, w])

    print(f"\n {'颜色':<16} {'xy':<20} {'重心坐标':<28} {'在色域内':>8}")
    print(" " + "-" * 76)

    tests = [
        ("纯红 (sRGB)", (0.6400, 0.3300), True),
        ("纯绿 (sRGB)", (0.3000, 0.6000), True),
        ("纯蓝 (sRGB)", (0.1500, 0.0600), True),
        ("D65 白", WHITE_XY, True),
        ("高饱和青", (0.050, 0.550), False),
        ("激光绿", (0.170, 0.797), False),
        ("深红 (Rec.2020)", (0.708, 0.292), False),
    ]

    correct = 0
    for name, p, expected in tests:
        bc = barycentric(np.array(p))
        if bc is None:
            continue
        inside = bool(np.all(bc >= -1e-9))
        mark = "OK" if inside == expected else "MISMATCH"
        if inside == expected:
            correct += 1
        print(
            f" {name:<16} ({p[0]:.4f},{p[1]:.4f})  "
            f"({bc[0]:+.3f},{bc[1]:+.3f},{bc[2]:+.3f})  {str(inside):>8}  {mark}"
        )

    print(f"\n -> {correct}/{len(tests)} 与预期一致")
    print(" -> 重心坐标有负值 = 在三角形外 = sRGB 表示不了")

    return correct


def main():
    check_transfer_function()
    check_quantization()
    check_gamut()

    print("\n" + "=" * 70)
    print("验证完成")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
