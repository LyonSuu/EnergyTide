"""半色调抖动的两个最小实现：有序抖动（Bayer）与误差扩散（Floyd–Steinberg）。

对应笔记：notes/halftone/digital-halftoning.md
  - ordered_dither()  → 笔记「一、有序抖动（Bayer 矩阵）」
  - floyd_steinberg() → 笔记「二、误差扩散（Floyd–Steinberg）」
  - check()           → 笔记「三、跑一遍看结果」里的自检表
  - demo()            → 笔记里的对照图和网点放大图

依赖：numpy, Pillow（见 requirements.txt）

用法
    python dither.py check
    python dither.py demo --outdir ../../notes/assets/halftone --prefix digital-halftoning
    python dither.py dither in.png out.png --method bayer --matrix 8
    python dither.py dither in.png out.png --method fs
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image


# ---------------------------------------------------------------------------
# 1. 有序抖动 / Ordered dithering（对应笔记「一」）
#
# 核心是一张 n×n 的阈值矩阵：每个像素和矩阵里对应位置的阈值比较，
# 大于等于阈值输出白（255），否则输出黑（0）。矩阵的阈值分布越均匀，
# 用黑点密度表达灰度的误差就越小。
# ---------------------------------------------------------------------------
def bayer_matrix(n: int) -> np.ndarray:
    """生成 n×n 的 Bayer 阈值矩阵（n 必须是 2 的幂）。

    递推关系（Bayer 1973）：
        M_2  = [[0, 2], [3, 1]]
        M_2n = [[4*M_n + 0, 4*M_n + 2],
                [4*M_n + 3, 4*M_n + 1]]

    4×4 展开后就是印刷/显示里常见的那张经典矩阵：
        0  8  2 10
       12  4 14  6
        3 11  1  9
       15  7 13  5
    """
    if n < 2 or (n & (n - 1)) != 0:
        raise ValueError("n 必须是 2 的幂（2, 4, 8, 16 ...）")

    m = np.array([[0, 2], [3, 1]], dtype=np.int64)
    while m.shape[0] < n:
        m = np.block(
            [
                [4 * m + 0, 4 * m + 2],
                [4 * m + 3, 4 * m + 1],
            ]
        )
    return m


def ordered_dither(gray: np.ndarray, n: int = 8) -> np.ndarray:
    """用 Bayer 矩阵做有序抖动。gray 为 uint8 灰度图。"""
    h, w = gray.shape
    m = bayer_matrix(n)
    # 阈值取 (M + 0.5) / n²，避免灰度 0 和 255 落在边界上产生偏差
    threshold = (m + 0.5) / (n * n)
    tiled = np.tile(threshold, (h // n + 1, w // n + 1))[:h, :w]
    return np.where(gray / 255.0 >= tiled, 255, 0).astype(np.uint8)


# ---------------------------------------------------------------------------
# 2. 误差扩散 / Error diffusion（对应笔记「二」）
#
# 逐像素做二值量化，把量化误差按权重摊给还没处理的邻居。
# Floyd–Steinberg (1976) 的四邻域权重：
#         X   7/16
#   3/16 5/16 1/16
# 误差扩散天然生成“蓝噪声”式的点分布，没有固定网点角度。
# ---------------------------------------------------------------------------
def floyd_steinberg(gray: np.ndarray) -> np.ndarray:
    """Floyd–Steinberg 误差扩散（扫描方向按行从左到右）。"""
    buf = gray.astype(np.float64)
    h, w = buf.shape
    out = np.zeros((h, w), dtype=np.uint8)

    for y in range(h):
        for x in range(w):
            old = buf[y, x]
            new = 255.0 if old >= 127.5 else 0.0
            out[y, x] = 255 if new == 255.0 else 0
            err = old - new

            if x + 1 < w:
                buf[y, x + 1] += err * 7 / 16
            if y + 1 < h:
                if x > 0:
                    buf[y + 1, x - 1] += err * 3 / 16
                buf[y + 1, x] += err * 5 / 16
                if x + 1 < w:
                    buf[y + 1, x + 1] += err * 1 / 16

    return out


# ---------------------------------------------------------------------------
# 3. 演示与自检（对应笔记「三」）
# ---------------------------------------------------------------------------
def make_gradient(width: int = 480, height: int = 160) -> np.ndarray:
    """水平灰度渐变 0 → 255。"""
    ramp = np.linspace(0, 255, width, dtype=np.float64)
    return np.tile(ramp, (height, 1)).astype(np.uint8)


def coverage(gray: np.ndarray, binary: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """按列统计平均灰度与实际黑点覆盖率，用来验证抖动是否守恒色调。"""
    want = gray.mean(axis=0) / 255.0          # 期望的黑点比例（0..1）
    got = (binary == 0).mean(axis=0)          # 实际黑像素比例
    return want, got


def check() -> None:
    """对平坦灰阶做自检：网点密度应接近目标灰度。"""
    print("灰阶  期望覆盖率   Bayer8    Floyd-Steinberg")
    for level in (0, 32, 64, 128, 192, 224, 255):
        flat = np.full((64, 64), level, dtype=np.uint8)
        b = ordered_dither(flat, 8)
        f = floyd_steinberg(flat)
        b_cov = (b == 0).mean()
        f_cov = (f == 0).mean()
        print(f"{level:>4}  {(255 - level) / 255:>10.3f}  {b_cov:>8.3f}  {f_cov:>16.3f}")


def demo(outdir: Path, prefix: str) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    gray = make_gradient()

    bayer = ordered_dither(gray, 8)
    fs = floyd_steinberg(gray)

    Image.fromarray(gray).save(outdir / f"{prefix}-input.png")
    Image.fromarray(bayer).save(outdir / f"{prefix}-bayer8.png")
    Image.fromarray(fs).save(outdir / f"{prefix}-fs.png")

    # 25% 覆盖率的平坦灰阶放大，看清网点结构（最近邻放大，保持硬边）
    flat = np.full((128, 128), 191, dtype=np.uint8)  # 191/255 → 约 25% 黑点
    zoom = 2
    for name, img in (
        (f"{prefix}-zoom-bayer8", ordered_dither(flat, 8)),
        (f"{prefix}-zoom-fs", floyd_steinberg(flat)),
    ):
        big = np.repeat(np.repeat(img[:96, :96], zoom, axis=0), zoom, axis=1)
        Image.fromarray(big).save(outdir / f"{name}.png")

    want, got = coverage(gray, fs)
    print(f"Floyd-Steinberg 逐列平均覆盖误差: {(got - want).mean():+.4f}")
    print(f"写出的文件: {sorted(p.name for p in outdir.glob(prefix + '*.png'))}")


def load_gray(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("L"))


def main() -> None:
    parser = argparse.ArgumentParser(description="有序抖动 / 误差扩散 演示")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_demo = sub.add_parser("demo", help="生成演示图")
    p_demo.add_argument("--outdir", type=Path, default=Path("out"))
    p_demo.add_argument("--prefix", default="demo", help="输出文件名前缀，通常用对应笔记名")

    p_one = sub.add_parser("dither", help="处理单张灰度图")
    p_one.add_argument("input", type=Path)
    p_one.add_argument("output", type=Path)
    p_one.add_argument("--method", choices=("bayer", "fs"), default="bayer")
    p_one.add_argument("--matrix", type=int, default=8, help="Bayer 矩阵阶数，2 的幂")

    sub.add_parser("check", help="平坦灰阶自检")

    args = parser.parse_args()

    if args.cmd == "demo":
        demo(args.outdir, args.prefix)
    elif args.cmd == "check":
        check()
    else:
        gray = load_gray(args.input)
        out = ordered_dither(gray, args.matrix) if args.method == "bayer" else floyd_steinberg(gray)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(out).save(args.output)
        print(f"已写出 {args.output}")


if __name__ == "__main__":
    main()
