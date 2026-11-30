# 有序抖动 / 误差扩散

对应笔记：[`notes/halftone/digital-halftoning.md`](../../../notes/halftone/digital-halftoning.md)

同一张灰度图分别用 Bayer 有序抖动（数字版 AM 网点）和 Floyd–Steinberg 误差扩散（接近 FM）处理，用来对照两种思路。

## 依赖

Python 3.9+：

```bash
pip install -r requirements.txt
```

## 入口

`dither.py`，三个子命令：

| 子命令 | 作用 |
| --- | --- |
| `check` | 平坦灰阶自检，打印期望覆盖率与实际黑点比例 |
| `demo` | 生成笔记用的对照图 |
| `dither` | 处理任意灰度图 |

## 运行

```bash
# 1. 自检（对应笔记里的覆盖率表）
python dither.py check

# 2. 生成笔记中的图
python dither.py demo --outdir ../../../notes/assets/halftone --prefix digital-halftoning

# 3. 处理自己的图
python dither.py dither input.png output.png --method bayer --matrix 8
python dither.py dither input.png output.png --method fs
```

## 预期输出

`check` 打印类似内容（覆盖率应与期望值接近）：

```
灰阶  期望覆盖率   Bayer8    Floyd-Steinberg
   0       1.000     1.000             1.000
  32       0.875     0.875             0.879
  64       0.749     0.750             0.751
 128       0.498     0.500             0.499
 192       0.247     0.250             0.244
 224       0.122     0.125             0.117
 255       0.000     0.000             0.000
```

`demo` 会在 `notes/assets/halftone/` 下写出 5 张图：`digital-halftoning-input.png`、`-bayer8.png`、`-fs.png`、`-zoom-bayer8.png`、`-zoom-fs.png`。

## 说明

- `--matrix` 可取 2、4、8、16（2 的幂），阶数越大能表示的灰阶越多、纹理越细；
- 误差扩散是纯 Python 逐像素循环，处理大图会慢，示例尺寸（480×160、128×128）是秒级。
