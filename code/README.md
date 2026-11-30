# 代码

笔记里能验证的概念，在这里放可运行的示例。一个示例一个目录，目录名跟着它对应的笔记走。

例如笔记 `notes/halftone/floyd-steinberg.md` 对应的示例是 `code/halftone/floyd-steinberg/`。

## 现有示例

| 目录 | 验证什么 |
| --- | --- |
| [`light/superposition/`](light/superposition/) | 场可加、能量不可加；光谱无穷维 vs 总能量 1 维；同色异谱 |
| [`color/spectrum-to-xyz/`](color/spectrum-to-xyz/) | 3×N 色匹配矩阵的秩与零空间；同色异谱的存在性；色度图 |
| [`color/cielab-delta-e/`](color/cielab-delta-e/) | XYZ↔Lab 换算、xy 不均匀性、ΔE76/94/00（ΔE00 用 Sharma 2005 数据校验） |
| [`color/srgb-quantization/`](color/srgb-quantization/) | 精确 sRGB 传递函数 vs gamma 2.2、8 位量化步长、色域三角形判定 |
| [`color/white-point-adaptation/`](color/white-point-adaptation/) | Bradford 与 XYZ Scaling 的 D65→D50 色适应对比 |
| [`color/cmyk-neugebauer/`](color/cmyk-neugebauer/) | Demichel 权重、CMYK→Lab 雅可比零空间、GCR 的数学根源（油墨光谱为示意数据） |
| [`halftone/digital-halftoning/`](halftone/digital-halftoning/) | Bayer 有序抖动与 Floyd–Steinberg 误差扩散，含覆盖率自检 |

## 每个示例要有

- 源码
- `README.md`：依赖、入口、运行命令、预期输出
- 依赖清单（`requirements.txt`、`package.json`、`*.csproj` 之类）

## 约定

- 写之前先看仓库里已有的示例，沿用同一套结构和命名。
- 能复用已有工具链就不另引框架；确实要引入，说明理由。
- 关键步骤注释清楚它对应笔记里的哪个概念，方便对着笔记回看。
- 示例要能直接跑通；跑不通就别提交，或者明说卡在哪。
- 生成出来的图和中间产物不进仓库，需要留的放 `notes/assets/`。

## 环境注意

- Windows 控制台默认 GBK，输出中文或 `²` 这类符号会报 `UnicodeEncodeError`。示例脚本里统一把 stdout 改成 UTF-8，或者运行时设 `$env:PYTHONIOENCODING='utf-8'`。
- numpy 2.0 移除了 `np.trapz`，改用 `np.trapezoid`。写新代码时注意，兼容旧环境就两个都处理。
