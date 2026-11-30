# 色彩空间

光的一个下游分支：光谱怎么被压成颜色，颜色又怎么被数值化、被设备再现。

这一层建立在「光」之上。光谱是无穷维，颜色是 3 维，中间那步有损压缩就是这里要讲的东西。再往后是设备和工程：同一组数字怎么在不同设备上看起来一样。

根层见 [`notes/light/`](../light/)。

## 已有笔记

按阅读顺序：

1. [从光谱到三刺激值：那条链断在哪](spectrum-to-tristimulus.md) — 视锥为什么给出 3 维、Grassmann 定律、CIE XYZ 的来历、3×N 矩阵的零空间与同色异谱
2. [CIELAB 与色差：为什么要再变一次](cielab-and-delta-e.md) — XYZ 为什么不均匀、Lab 的立方根压缩、ΔE76/94/00 三代色差
3. [sRGB：传递函数与 8 位量化的代价](srgb-and-quantization.md) — 分段传递函数、gamma 2.2 近似的误差、暗部色带的量化根源、色域三角形
4. [色彩管理：白点适配与 ICC 的基本逻辑](color-management.md) — PCS 为什么是 D50、Bradford 色适应、四种渲染意图、色彩管理的边界
5. [CMYK 的色彩计算：为什么不能像 RGB 那样算](cmyk-color-computation.md) — Neugebauer 方程、四维到三维、零空间与黑版生成

工艺侧的 GCR/UCR 见 [`notes/halftone/cmyk-gcr-ucr.md`](../halftone/cmyk-gcr-ucr.md)。

## 计划写的主题

- 广色域：Display P3、Rec.2020 与 sRGB 的关系
- 色适应模型：CIECAM02 / CAM16 的基本结构
- HDR 与色彩：不同传递函数（PQ、HLG）

## 对应代码

| 目录 | 验证什么 |
| --- | --- |
| [`code/color/spectrum-to-xyz/`](../../code/color/spectrum-to-xyz/) | 3×N 矩阵的秩与零空间、同色异谱、色度图 |
| [`code/color/cielab-delta-e/`](../../code/color/cielab-delta-e/) | Lab 换算、xy 不均匀性、ΔE76/94/00（ΔE00 用 Sharma 2005 数据校验） |
| [`code/color/srgb-quantization/`](../../code/color/srgb-quantization/) | 精确传递函数 vs gamma 2.2、8 位量化步长、色域三角形判定 |
| [`code/color/white-point-adaptation/`](../../code/color/white-point-adaptation/) | Bradford vs XYZ Scaling 的 D65→D50 色适应 |
| [`code/color/cmyk-neugebauer/`](../../code/color/cmyk-neugebauer/) | Demichel 权重、CMYK→Lab 雅可比的零空间、GCR 的数学根源 |
