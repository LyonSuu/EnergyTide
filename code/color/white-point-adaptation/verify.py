"""
验证白点适配（chromatic adaptation）。

对应笔记：notes/color/color-management.md 第三节

两件事：
  1. 实现 Bradford 与 XYZ Scaling 两种 CAT，D65 -> D50，比较差异
  2. 验证 CAT 的基本性质：源白点应该精确映射到目标白点

用法：
    python verify.py
"""

import sys

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

# CIE 标准光源白点（XYZ，2° 观察者，Y 归一化到 100）
WHITE_D65 = np.array([95.047, 100.000, 108.883])
WHITE_D50 = np.array([96.422, 100.000, 82.521])

# Bradford 锥体响应矩阵（Lam 1985，被 ICC 采用）
BRADFORD_M = np.array(
    [
        [0.8951, 0.2664, -0.1614],
        [-0.7502, 1.7135, 0.0367],
        [0.0389, -0.0685, 1.0296],
    ]
)


def compute_cat(src_white, dst_white, cone_matrix):
    """按 von Kries 型构造色适应矩阵。

    步骤：
      1. 用锥体矩阵把源/目标白点转到锥体空间
      2. 在锥体空间做对角缩放
      3. 转回 XYZ
    """
    src_cone = cone_matrix @ src_white
    dst_cone = cone_matrix @ dst_white
    scale = np.diag(dst_cone / src_cone)
    return np.linalg.inv(cone_matrix) @ scale @ cone_matrix


def cat_bradford(src, dst):
    return compute_cat(src, dst, BRADFORD_M)


def cat_xyz_scaling(src, dst):
    """最简单的做法：直接在 XYZ 三个通道上缩放（等价于锥体矩阵是单位阵）。"""
    return compute_cat(src, dst, np.eye(3))


def check_white_mapping():
    """CAT 的基本性质：源白点必须精确落到目标白点。"""
    print("=" * 70)
    print("1. 白点映射性质")
    print("=" * 70)

    for name, cat in [
        ("Bradford", cat_bradford(WHITE_D65, WHITE_D50)),
        ("XYZ Scaling", cat_xyz_scaling(WHITE_D65, WHITE_D50)),
    ]:
        mapped = cat @ WHITE_D65
        err = np.abs(mapped - WHITE_D50).max()
        print(f"\n {name}")
        print(f"  D65 白点 {WHITE_D65} -> 映射后 {mapped.round(6)}")
        print(f"  目标 D50 {WHITE_D50}")
        print(f"  最大误差 = {err:.2e}")
        print(f"  精确落到目标？ {err < 1e-9}")

    print("\n -> 两种方法都满足这个性质（构造上就该满足）")
    print(" -> 所以这个测试不能区分好坏，区别在中间颜色的处理")

    return True


def check_color_difference():
    """对同样的颜色，两种 CAT 的结果差多少。"""
    print("\n" + "=" * 70)
    print("2. 同一颜色，两种 CAT 的结果差异")
    print("=" * 70)

    cat_b = cat_bradford(WHITE_D65, WHITE_D50)
    cat_x = cat_xyz_scaling(WHITE_D65, WHITE_D50)

    # 几个代表性颜色（XYZ，Y=50 量级）
    samples = [
        ("中性灰", np.array([47.52, 50.00, 54.44])),
        ("饱和红", np.array([41.24, 21.26, 1.93])),
        ("饱和绿", np.array([35.76, 71.52, 11.92])),
        ("饱和蓝", np.array([18.05, 7.22, 95.05])),
        ("高饱和品红", np.array([59.67, 25.00, 60.00])),
    ]

    print(f"\n {'颜色':<12} {'Bradford (D50)':<28} {'XYZ Scaling (D50)':<28} {'最大差':>8}")
    print(" " + "-" * 82)

    diffs = []
    for name, xyz in samples:
        b = cat_b @ xyz
        x = cat_x @ xyz
        d = np.abs(b - x).max()
        diffs.append(d)
        print(
            f" {name:<12} "
            f"({b[0]:6.2f},{b[1]:6.2f},{b[2]:6.2f})".ljust(28)
            + f" ({x[0]:6.2f},{x[1]:6.2f},{x[2]:6.2f})".ljust(28)
            + f" {d:>8.2f}"
        )

    print(f"\n 平均差异 = {np.mean(diffs):.2f}，最大 {max(diffs):.2f}")
    print(" -> 两种方法在中间色上给出不同结果")
    print(" -> Bradford 用实测锥体响应，是 ICC 的默认选择")
    print(" -> XYZ Scaling 简单但在饱和色上偏差明显，一般不用于生产")


def check_neutral_preservation():
    """中性灰（与白点等比例）经过 CAT 后仍是中性灰。"""
    print("\n" + "=" * 70)
    print("3. 中性灰的保持")
    print("=" * 70)

    cat_b = cat_bradford(WHITE_D65, WHITE_D50)
    cat_x = cat_xyz_scaling(WHITE_D65, WHITE_D50)

    # 中性灰 = 白点乘以 0.5
    gray = WHITE_D65 * 0.5

    for name, cat in [("Bradford", cat_b), ("XYZ Scaling", cat_x)]:
        out = cat @ gray
        expected = WHITE_D50 * 0.5
        err = np.abs(out - expected).max()
        print(f"\n {name}")
        print(f"  灰 = D65 * 0.5 -> {out.round(4)}")
        print(f"  期望 = D50 * 0.5 -> {expected.round(4)}")
        print(f"  误差 = {err:.2e}")

    print("\n -> 中性灰必须精确保持为中性（比例关系不变）")
    print(" -> 这是色适应最重要的性质之一：白纸还得是白的")


def main():
    check_white_mapping()
    check_color_difference()
    check_neutral_preservation()

    print("\n" + "=" * 70)
    print("验证完成")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
