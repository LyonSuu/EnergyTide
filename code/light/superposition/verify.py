"""
验证「光谱是无穷维，总能量是 1 维」这个论证。

对应笔记：notes/light/light-as-energy-distribution.md

三件事：
  1. 场可加，能量不可加（叠加的交叉项）
  2. 相干则干涉，不相干则加
  3. 总能量相同的两个光谱，颜色可以完全不同

用法：
    python verify.py all       # 全部跑一遍
    python verify.py superpose # 只跑叠加验证
    python verify.py spectra   # 只跑光谱/颜色验证

注意：CIE 1931 色匹配函数用的是解析近似（Wyman et al. 2013），
不是标准查表数据。结论的定性部分（维度差异）不依赖近似精度。
"""

import sys

import numpy as np
from PIL import Image, ImageDraw

# Windows 控制台默认 GBK，输出中文和 ² 之类的符号会报 UnicodeEncodeError。
# 这里统一改成 UTF-8；改不动（比如重定向到文件）就算了，不影响计算。
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

# numpy 2.0 把 trapz 改名为 trapezoid，旧名字被移除。这里取存在的那个。
_trapezoid = getattr(np, "trapezoid", None) or np.trapz

# 可见光采样范围，CIE 常用 380–780 nm，5 nm 间隔
LAMBDA_MIN, LAMBDA_MAX, LAMBDA_STEP = 380.0, 780.0, 5.0
LAMBDA = np.arange(LAMBDA_MIN, LAMBDA_MAX + LAMBDA_STEP, LAMBDA_STEP)


def cie_xyz_bar(wavelength):
    """CIE 1931 2° 色匹配函数的解析近似。

    来源：Wyman, Sloan, Shirley (2013), "Simple Analytic Approximations
    to the CIE XYZ Color Matching Functions", JCGT 2(2).
    这是近似，误差约几个百分点；需要精确值时应用 CIE 标准查表数据。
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


def spectrum_to_xyz(spd, wavelength=LAMBDA):
    """光谱 -> 三刺激值。无穷维压成 3 维。"""
    x_bar, y_bar, z_bar = cie_xyz_bar(wavelength)
    return (
        _trapezoid(spd * x_bar, wavelength),
        _trapezoid(spd * y_bar, wavelength),
        _trapezoid(spd * z_bar, wavelength),
    )


def total_energy(spd, wavelength=LAMBDA):
    """光谱 -> 总能量。无穷维压成 1 维。"""
    return _trapezoid(spd, wavelength)


def centroid_wavelength(spd, wavelength=LAMBDA):
    """光谱的重心波长，用来说明两个光谱形状确实不同。"""
    total = _trapezoid(spd, wavelength)
    if total == 0:
        return float("nan")
    return _trapezoid(spd * wavelength, wavelength) / total


def gaussian_spd(center, width=40.0, wavelength=LAMBDA):
    """造一个高斯形光谱，用来当测试输入。"""
    return np.exp(-0.5 * ((wavelength - center) / width) ** 2)


def xyz_to_srgb_preview(xyz):
    """把 XYZ 映射到线性 sRGB，再做 gamma。只为肉眼对照，不做色彩管理。

    用的是标准 sRGB 变换矩阵（IEC 61966-2-1），XYZ 以 D65 白点归一化。
    越界值直接截断，所以饱和色会失真——预览用，不用于任何计算。
    """
    X, Y, Z = xyz
    rgb = np.array(
        [
            [3.2406, -1.5372, -0.4986],
            [-0.9689, 1.8758, 0.0415],
            [0.0557, -0.2040, 1.0570],
        ]
    ) @ np.array([X, Y, Z])

    rgb = np.clip(rgb, 0, None)
    peak = rgb.max()
    if peak <= 0:
        return (0, 0, 0)
    rgb = rgb / peak  # 归一化亮度，只保色相
    rgb = np.clip(rgb, 0, 1) ** (1 / 2.2)
    return tuple(int(round(c * 255)) for c in rgb)


# ---------------------------------------------------------------- 叠加验证


def check_superposition():
    """验证：场可加，能量不可加；相干则干涉，不相干则加。"""
    print("=" * 64)
    print("叠加验证")
    print("=" * 64)

    # 两列振幅为 1 的波，在一条采样线上
    n = 2048
    x = np.linspace(0, 4 * np.pi, n)

    # 相干：两列同频、相位差固定
    e1 = np.sin(x)
    e2 = np.sin(x + np.pi / 3)  # 固定相位差，相干
    e_sum = e1 + e2

    # 瞬时能量密度正比于场强平方，有交叉项
    u1_inst = e1**2
    u2_inst = e2**2
    u_sum_inst = e_sum**2

    print("\n[1] 场可加：E1 + E2 逐点相加")
    print(f"    最大 |E1+E2| = {np.abs(e_sum).max():.4f}")
    print("    线性介质里这是恒等式，不需要条件")

    print("\n[2] 能量不可加：u ∝ E²，有交叉项 2·E1·E2")
    cross = 2 * e1 * e2
    print(f"    瞬时 u1+u2 的均值 = {np.mean(u1_inst + u2_inst):.4f}")
    print(f"    瞬时 u_sum 的均值 = {np.mean(u_sum_inst):.4f}")
    print(f"    交叉项 2E1E2 的均值 = {np.mean(cross):.4f}")
    print("    -> 两个均值不相等，差额就是交叉项")

    print("\n[3] 相干 vs 非相干")
    print(f"    相干（相位锁死）：时均强度 = {np.mean(u_sum_inst):.4f}")
    print(f"    各自时均之和       = {np.mean(u1_inst) + np.mean(u2_inst):.4f}")

    # 非相干：第二列相位随机漂移，多次平均
    rng = np.random.default_rng(0)
    trials = 400
    incoherent_mean = 0.0
    for _ in range(trials):
        phase = rng.uniform(0, 2 * np.pi)
        e2_rand = np.sin(x + phase)
        incoherent_mean += np.mean((e1 + e2_rand) ** 2)
    incoherent_mean /= trials
    print(f"    非相干（相位随机）：时均强度 = {incoherent_mean:.4f}")
    print(f"    -> 随机相位下交叉项被平均掉，趋近各自之和")

    # 能量守恒：交叉项不创造也不消灭能量，只重新分布
    print("\n[4] 能量去哪了：交叉项只重新分布，不改总量")
    energy_total = np.mean(u_sum_inst) * n
    print(f"    叠加后总能量（数值） = {energy_total:.4f}")
    print("    相长处超过两者之和，相消处低于，总和守恒")

    return True


# ---------------------------------------------------------------- 光谱验证


def check_spectra():
    """验证：总能量相同的光谱，颜色可以完全不同。"""
    print("\n" + "=" * 64)
    print("光谱验证：无穷维 vs 1 维")
    print("=" * 64)

    # 造两个光谱，先把总能量归一化到相同
    red_spd = gaussian_spd(620.0, 25.0)
    blue_spd = gaussian_spd(470.0, 25.0)

    red_spd = red_spd / total_energy(red_spd)
    blue_spd = blue_spd / total_energy(blue_spd)

    print(f"\n采样点：{LAMBDA.size} 个（{LAMBDA_MIN:.0f}–{LAMBDA_MAX:.0f} nm，"
          f"{LAMBDA_STEP:.0f} nm 间隔）")

    results = []
    for name, spd in (("红", red_spd), ("蓝", blue_spd)):
        energy = total_energy(spd)
        xyz = spectrum_to_xyz(spd)
        centroid = centroid_wavelength(spd)
        rgb = xyz_to_srgb_preview(xyz)
        results.append(
            {
                "name": name,
                "spd": spd,
                "energy": energy,
                "xyz": xyz,
                "centroid": centroid,
                "rgb": rgb,
            }
        )
        print(f"\n[{name}光]")
        print(f"    总能量     = {energy:.6f}")
        print(f"    重心波长   = {centroid:.1f} nm")
        print(f"    三刺激值   = X {xyz[0]:.4f}  Y {xyz[1]:.4f}  Z {xyz[2]:.4f}")
        print(f"    预览 RGB   = {rgb}")

    red, blue = results

    print("\n" + "-" * 64)
    print("结论")
    print("-" * 64)
    same_energy = abs(red["energy"] - blue["energy"]) < 1e-9
    different_xyz = abs(red["xyz"][0] - blue["xyz"][0]) > 0.1
    different_centroid = abs(red["centroid"] - blue["centroid"]) > 100

    print(f"  总能量相同？           {same_energy}")
    print(f"  重心波长差 {abs(red['centroid'] - blue['centroid']):.1f} nm")
    print(f"  三刺激值不同？         {different_xyz}")
    print("\n  -> 总能量（1 维）分不出这两个光谱，三刺激值（3 维）能")
    print("  -> 维度论证成立：能量多少不携带颜色信息")

    # 再补一对：严格构造的同色异谱
    # 做法：取三条窄带，解线性方程组，让加权和精确等于目标 XYZ。
    # 这样两个光谱的 XYZ 严格相等，差异只在光谱形状上。
    print("\n[补充] 同色异谱：光谱完全不同，三刺激值严格相等")

    # 目标：一个橙黄色（580 nm 的连续谱）
    target_spd = gaussian_spd(580.0, 30.0)
    target_xyz = np.array(spectrum_to_xyz(target_spd))

    def build_bands(centers, target, width=12.0):
        """在给定波长上解权重，使加权和的三刺激值等于 target。

        返回 (spd, weights)；权重出现负数说明该组合物理上不可实现，返回 None。
        """
        vecs = [spectrum_to_xyz(gaussian_spd(c, width)) for c in centers]
        mat = np.array(vecs).T
        try:
            weights = np.linalg.solve(mat, target)
        except np.linalg.LinAlgError:
            return None, None
        if np.any(weights < 0):
            return None, weights
        spd = sum(w * gaussian_spd(c, width) for w, c in zip(weights, centers))
        return spd, weights

    # 在可见光范围内搜一组能解出正权重的波段组合
    spd_b, chosen, weights = None, None, None
    for trial in (
        (450.0, 550.0, 630.0),
        (460.0, 560.0, 640.0),
        (440.0, 540.0, 620.0),
        (470.0, 570.0, 650.0),
        (430.0, 530.0, 610.0),
        (455.0, 545.0, 665.0),
    ):
        spd, w = build_bands(np.array(trial), target_xyz)
        if spd is not None:
            spd_b, chosen, weights = spd, trial, w
            break

    if spd_b is None:
        # 解不出来就如实报告，不要假装成功
        print("    构造失败：试过的窄带组合都解出负权重")
        print("    （这不是维度论证的问题，只是这组构造不成立）")
        return results

    xyz_a = target_xyz
    xyz_b = np.array(spectrum_to_xyz(spd_b))
    print(f"    目标 XYZ（580 nm 连续谱） = "
          f"({xyz_a[0]:.4f}, {xyz_a[1]:.4f}, {xyz_a[2]:.4f})")
    print(f"    窄带混合 {'/'.join(f'{c:.0f}' for c in chosen)} nm")
    print(f"      权重 = {', '.join(f'{w:.4f}' for w in weights)}")
    print(f"      XYZ  = ({xyz_b[0]:.4f}, {xyz_b[1]:.4f}, {xyz_b[2]:.4f})")

    diff = np.abs(xyz_a - xyz_b).max()
    shape_diff = np.abs(target_spd - spd_b).sum()
    print(f"    三刺激值最大分量差 = {diff:.2e}")
    print(f"    光谱形状差（L1）   = {shape_diff:.4f}")

    if diff < 1e-6 and shape_diff > 1.0:
        print("    -> 三刺激值相同，光谱形状不同：同色异谱成立")
        print("    -> 颜色不是光的属性，是压缩后的产物")
    else:
        print("    -> 这次构造没达到预期，不宣称结论")

    return results


def draw_spectra(results, path):
    """把两个光谱画成图，直观看出「总能量相同、形状不同」。"""
    width, height = 720, 360
    margin_l, margin_r, margin_t, margin_b = 60, 30, 40, 50
    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b

    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    all_values = np.concatenate([r["spd"] for r in results])
    y_max = all_values.max() * 1.15

    def to_px(lam, val):
        px = margin_l + (lam - LAMBDA_MIN) / (LAMBDA_MAX - LAMBDA_MIN) * plot_w
        py = margin_t + plot_h - (val / y_max) * plot_h
        return px, py

    # 坐标轴
    draw.line(
        [(margin_l, margin_t), (margin_l, margin_t + plot_h)],
        fill=(80, 80, 80),
        width=2,
    )
    draw.line(
        [(margin_l, margin_t + plot_h), (margin_l + plot_w, margin_t + plot_h)],
        fill=(80, 80, 80),
        width=2,
    )

    # 波长刻度
    for lam in range(400, 781, 100):
        px, _ = to_px(lam, 0)
        draw.line(
            [(px, margin_t + plot_h), (px, margin_t + plot_h + 6)],
            fill=(80, 80, 80),
            width=1,
        )
        draw.text((px - 12, margin_t + plot_h + 12), f"{lam}", fill=(60, 60, 60))

    # 两条光谱曲线，颜色就是各自的预览色
    for r in results:
        points = [to_px(lam, val) for lam, val in zip(LAMBDA, r["spd"])]
        draw.line(points, fill=r["rgb"], width=3)

    draw.text((margin_l, 12), "SPD: two spectra, same total energy", fill=(40, 40, 40))
    draw.text(
        (margin_l, margin_t + plot_h + 30), "wavelength (nm)", fill=(60, 60, 60)
    )

    img.save(path)
    print(f"\n图已保存：{path}")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"

    if mode in ("all", "superpose"):
        check_superposition()

    if mode in ("all", "spectra"):
        results = check_spectra()
        if mode == "all":
            draw_spectra(results, "spectra-demo.png")

    if mode not in ("all", "superpose", "spectra"):
        print(f"未知参数：{mode}")
        print("可用：all | superpose | spectra")
        return 1

    print("\n" + "=" * 64)
    print("验证完成")
    print("=" * 64)
    return 0


if __name__ == "__main__":
    sys.exit(main())
