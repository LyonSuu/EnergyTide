"""
验证「光谱 -> 三刺激值」是一次有损压缩：3xN 矩阵的零空间。

对应笔记：notes/color/spectrum-to-tristimulus.md 第四节

三件事：
  1. 构造 3xN 色匹配矩阵，算秩和零空间维数
  2. 从零空间取向量加到光谱上，验证 XYZ 严格不变、光谱明显改变
  3. 多个不同光谱映射到同一色度坐标，画图展示

用法：
    python verify.py
"""

import sys

import numpy as np
from PIL import Image, ImageDraw

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

_trapezoid = getattr(np, "trapezoid", None) or np.trapz

LAMBDA_MIN, LAMBDA_MAX, LAMBDA_STEP = 380.0, 780.0, 5.0
LAMBDA = np.arange(LAMBDA_MIN, LAMBDA_MAX + LAMBDA_STEP, LAMBDA_STEP)
N = LAMBDA.size


def cie_xyz_bar(wavelength):
    """CIE 1931 2° 色匹配函数的解析近似。

    来源：Wyman, Sloan, Shirley (2013), "Simple Analytic Approximations
    to the CIE XYZ Color Matching Functions", JCGT 2(2).
    近似值，误差几个百分点；需要精确值用 CIE 标准查表数据。
    """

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


def build_cmf_matrix():
    """把色匹配函数离散成 3xN 矩阵 A。

    三刺激值 = A @ s，其中 s 是 N 维光谱向量。
    """
    x_bar, y_bar, z_bar = cie_xyz_bar(LAMBDA)
    return np.vstack([x_bar, y_bar, z_bar])


def spectrum_to_xyz(spd, matrix):
    """用矩阵乘法算三刺激值（离散形式，不做梯形积分加权）。"""
    return matrix @ spd


def gaussian_spd(center, width=30.0):
    return np.exp(-0.5 * ((LAMBDA - center) / width) ** 2)


def check_rank_and_nullspace(A):
    """核心验证：秩最多 3，零空间维数 = N - rank。"""
    print("=" * 68)
    print("1. 3xN 矩阵的秩与零空间")
    print("=" * 68)

    print(f"\n N = {N}（{LAMBDA_MIN:.0f}–{LAMBDA_MAX:.0f} nm，{LAMBDA_STEP:.0f} nm 采样）")
    print(f" 矩阵形状 = {A.shape}")

    u, s, vt = np.linalg.svd(A)
    rank = np.linalg.matrix_rank(A)
    nullity = N - rank

    print(f"\n 奇异值 = {', '.join(f'{v:.4f}' for v in s)}")
    print(f" 秩         = {rank}")
    print(f" 零空间维数 = {nullity}")
    print(f"\n -> 存在 {nullity} 维的光谱差异，压成 XYZ 后完全看不出来")

    return rank, nullity, vt


def check_nullspace_verification(A, vt):
    """从零空间取向量加到光谱上，验证 XYZ 不变。"""
    print("\n" + "=" * 68)
    print("2. 零空间向量加到光谱上：XYZ 不变，光谱变了")
    print("=" * 68)

    # 零空间基 = vt 的最后 (N - rank) 行
    rank = np.linalg.matrix_rank(A)
    null_basis = vt[rank:]

    # 取第一个零空间基向量
    null_vec = null_basis[0]

    base_spd = gaussian_spd(560.0, 40.0)
    perturbed = base_spd + 0.5 * null_vec

    xyz_base = spectrum_to_xyz(base_spd, A)
    xyz_pert = spectrum_to_xyz(perturbed, A)

    diff_xyz = np.abs(xyz_base - xyz_pert).max()
    # 用 L1 距离衡量光谱差异，并归一化到基础光谱的量级
    scale = np.abs(base_spd).sum()
    diff_spd = np.abs(perturbed - base_spd).sum() / scale

    print(f"\n 基础光谱 XYZ    = ({xyz_base[0]:.6f}, {xyz_base[1]:.6f}, {xyz_base[2]:.6f})")
    print(f" 扰动后光谱 XYZ  = ({xyz_pert[0]:.6f}, {xyz_pert[1]:.6f}, {xyz_pert[2]:.6f})")
    print(f" XYZ 最大分量差  = {diff_xyz:.2e}")
    print(f" 光谱相对变化    = {diff_spd:.4f}（L1 / 基础光谱 L1）")

    # 检查扰动后是否仍有负值（物理上不可实现）
    negative = perturbed.min() < 0

    print(f"\n 光谱出现负值？  = {negative}")
    if negative:
        print(" 注意：这个零空间向量让光谱出现负值，物理上不可实现。")
        print(" 这恰恰说明零空间很宽：数学上允许的差异远多于物理上可行的。")
        print(" 找一个全正的同色异谱对，见第 3 节。")

    ok = diff_xyz < 1e-9
    print(f"\n -> XYZ 不变：{ok}")
    if ok:
        print(" -> 压缩确实丢掉了这一整个方向的信息")

    return null_vec


def build_positive_metamers(A):
    """构造一对物理可行（全非负）的同色异谱光谱。

    做法：取三条窄带，解权重使加权和等于目标 XYZ。
    """
    print("\n" + "=" * 68)
    print("3. 物理可行的同色异谱对")
    print("=" * 68)

    target_spd = gaussian_spd(580.0, 30.0)
    target_xyz = spectrum_to_xyz(target_spd, A)

    def solve_bands(centers, width=10.0):
        vecs = [spectrum_to_xyz(gaussian_spd(c, width), A) for c in centers]
        mat = np.array(vecs).T
        try:
            weights = np.linalg.solve(mat, target_xyz)
        except np.linalg.LinAlgError:
            return None, None
        if np.any(weights < 0):
            return None, None
        spd = sum(w * gaussian_spd(c, width) for w, c in zip(weights, centers))
        return spd, weights

    candidates = [
        (450.0, 550.0, 630.0),
        (460.0, 560.0, 640.0),
        (440.0, 540.0, 620.0),
        (470.0, 570.0, 650.0),
    ]

    for centers in candidates:
        spd, w = solve_bands(np.array(centers))
        if spd is None:
            continue
        xyz = spectrum_to_xyz(spd, A)
        diff = np.abs(xyz - target_xyz).max()
        shape_diff = np.abs(spd - target_spd).sum() / np.abs(target_spd).sum()

        print(f"\n 目标：580 nm 连续谱")
        print(f" XYZ = ({target_xyz[0]:.4f}, {target_xyz[1]:.4f}, {target_xyz[2]:.4f})")
        print(f"\n 构造：{centers[0]:.0f}/{centers[1]:.0f}/{centers[2]:.0f} nm 三条窄带")
        print(f" 权重 = {', '.join(f'{v:.4f}' for v in w)}")
        print(f" XYZ  = ({xyz[0]:.4f}, {xyz[1]:.4f}, {xyz[2]:.4f})")
        print(f"\n XYZ 最大分量差 = {diff:.2e}")
        print(f" 光谱相对差     = {shape_diff:.4f}")
        print(f" 全非负？       = {spd.min() >= 0}")

        if diff < 1e-9 and spd.min() >= 0:
            print("\n -> 物理可行的同色异谱对成立")
            return target_spd, spd

    print("\n 没找到全正解，不宣称结论")
    return None, None


def chromaticity(xyz):
    s = xyz.sum()
    if s <= 0:
        return (np.nan, np.nan)
    return (xyz[0] / s, xyz[1] / s)


def draw_diagram(A, spd_a, spd_b, path):
    """画色度图，标出几条光谱坐标，以及同色异谱对落在同一点。

    注意：这里用的是解析近似 CMF，在两端（<420 nm、>660 nm）误差明显，
    所以光谱轨迹只画中段，且图上明确标注是近似。
    精确的色度图应该用 CIE 标准查表数据。
    """
    width, height = 620, 560
    margin = 60
    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    plot_w = width - 2 * margin
    plot_h = height - 2 * margin

    def to_px(x, y):
        # 色度图范围大致 x: 0-0.8, y: 0-0.9
        px = margin + (x / 0.8) * plot_w
        py = height - margin - (y / 0.9) * plot_h
        return px, py

    def valid(x, y):
        """过滤掉解析近似在两端产生的异常坐标。"""
        return (
            np.isfinite(x)
            and np.isfinite(y)
            and 0.0 <= x <= 0.8
            and 0.0 <= y <= 0.9
        )

    # 坐标轴
    draw.line([(margin, height - margin), (margin + plot_w, height - margin)],
              fill=(90, 90, 90), width=1)
    draw.line([(margin, margin), (margin, height - margin)],
              fill=(90, 90, 90), width=1)

    # 光谱轨迹：用窄高斯窗扫过可见光中段，避开解析近似失真的两端
    locus = []
    for lam in np.arange(420.0, 661.0, 2.0):
        spd = gaussian_spd(lam, 2.0)
        x, y = chromaticity(spectrum_to_xyz(spd, A))
        if valid(x, y):
            locus.append(to_px(x, y))
    if len(locus) > 1:
        draw.line(locus, fill=(60, 60, 60), width=2)

    # 若干测试光谱
    samples = [
        (450.0, (0, 70, 200)),
        (500.0, (0, 150, 90)),
        (580.0, (200, 160, 0)),
        (650.0, (200, 40, 30)),
    ]
    for center, color in samples:
        spd = gaussian_spd(center, 25.0)
        x, y = chromaticity(spectrum_to_xyz(spd, A))
        if not valid(x, y):
            continue
        px, py = to_px(x, y)
        draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=color)
        draw.text((px + 8, py - 6), f"{center:.0f}", fill=(50, 50, 50))

    # 同色异谱对：两个不同光谱，应该落在同一点
    if spd_a is not None and spd_b is not None:
        xa, ya = chromaticity(spectrum_to_xyz(spd_a, A))
        xb, yb = chromaticity(spectrum_to_xyz(spd_b, A))
        if valid(xa, ya) and valid(xb, yb):
            pxa, pya = to_px(xa, ya)
            pxb, pyb = to_px(xb, yb)
            r = 12
            # 两个点分别画，肉眼可见重合
            draw.ellipse([pxa - r, pya - r, pxa + r, pya + r],
                         outline=(180, 0, 0), width=2)
            draw.ellipse([pxb - r + 3, pyb - r + 3, pxb + r - 3, pyb + r - 3],
                         outline=(0, 90, 180), width=2)
            dist = np.hypot(pxa - pxb, pya - pyb)
            draw.text((pxa + 15, pya - 8),
                      f"metamers (d={dist:.2f}px)", fill=(150, 0, 0))

    draw.text((margin, 20),
              "CIE 1931 chromaticity — analytic CMF approx., mid-range only",
              fill=(40, 40, 40))
    draw.text((margin, 36),
              "endpoint distortion of the approximation is known; use CIE tables for exactness",
              fill=(120, 120, 120))
    draw.text((margin + plot_w - 30, height - margin + 28), "x", fill=(60, 60, 60))
    draw.text((margin - 18, margin - 16), "y", fill=(60, 60, 60))

    img.save(path)
    print(f"\n图已保存：{path}")
    if spd_a is not None and spd_b is not None:
        xa, ya = chromaticity(spectrum_to_xyz(spd_a, A))
        xb, yb = chromaticity(spectrum_to_xyz(spd_b, A))
        print(f" 同色异谱对色度：A=({xa:.6f}, {ya:.6f})  B=({xb:.6f}, {yb:.6f})")
        print(f" 像素距离 = {np.hypot(*[(xa-xb)/0.8*plot_w, (ya-yb)/0.9*plot_h]):.4f} px")


def main():
    A = build_cmf_matrix()
    rank, nullity, vt = check_rank_and_nullspace(A)
    check_nullspace_verification(A, vt)
    spd_a, spd_b = build_positive_metamers(A)

    out = "chromaticity-demo.png"
    draw_diagram(A, spd_a, spd_b, out)

    print("\n" + "=" * 68)
    print("验证完成")
    print("=" * 68)
    return 0


if __name__ == "__main__":
    sys.exit(main())
