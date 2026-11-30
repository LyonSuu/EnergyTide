# EnergyTide

> Is color caused by energy fluctuations？

这是仓库最初的问题，也是它要追的东西。

但这个问题的根不在颜色上——**在光上**。颜色只是光的一个下游分支，不是主干。

光携带能量；能量按波长和时间分布，这个分布形态像潮汐。EnergyTide 描述的就是这一层：光本身。颜色、成像、照明、显示，都是从它身上各自取走一部分属性的下游分支。

## 目录

| 路径 | 放什么 |
| --- | --- |
| [`notes/`](notes/) | 学习笔记，一篇 Markdown 讲一个主题 |
| [`notes/light/`](notes/light/) | 光本身：光谱、相干、偏振、传播 |
| [`notes/color/`](notes/color/) | 光的一个分支：颜色感知与色彩空间 |
| [`notes/halftone/`](notes/halftone/) | 光的一个分支：用有限油墨近似连续调 |
| [`notes/imaging/`](notes/imaging/) | 光的一个分支：图像处理、显示与印刷 |
| [`code/`](code/) | 可运行代码，按主题分目录，和 `notes/` 对应 |

## 层次

```
光（能量在波长与时间上的分布）
├── 光与物质作用    吸收、发射、散射、干涉
└── 下游分支
    ├── 颜色感知    把光谱压成三刺激值
    ├── 成像        空间分布
    ├── 照明        能量与光谱
    └── 通信        相位与相干性
```

各分支并列，颜色没有特权。它们各自取走光的一部分属性，丢掉其余。

## 这条链断在哪

从光到颜色不是连续推导出来的，中间有个断点：

- 光谱是连续函数，无穷维
- 压成三刺激值，3 维
- 压成总能量，1 维

颜色保住了 3 维，其余丢弃——所以它是「有损但够用的压缩」。总能量是 1 维，颜色信息几乎全丢。

「Energy」如果照字面读成能量的多少，名字恰好丢掉颜色。它描述的是亮度，不是颜色。要让名字站住，只有一种读法：Energy 指能量在波长上的分布，Tide 指这个分布的形态。

## 笔记

- 一篇讲一个主题，文件名用 `kebab-case`，按主题放子目录。
- 概念先说清楚再举例；能验证的配一段可运行代码。
- 算法、公式、参数、标准要标出处（论文、标准编号、权威文档）。
- 暂时核不实的，直接标「待核实」。

细则见 [`notes/README.md`](notes/README.md)。

## 已有笔记

**根层：光**

- [光：能量在波长上的分布](notes/light/light-as-energy-distribution.md)
- [光谱：能量在波长上怎么分配](notes/light/spectral-power-distribution.md)
- [叠加：场可加，能量不可加](notes/light/superposition.md)

**分支：颜色**

按顺序：光谱 → 三刺激值 → Lab/色差 → sRGB → 色彩管理

- [从光谱到三刺激值：那条链断在哪](notes/color/spectrum-to-tristimulus.md)
- [CIELAB 与色差：为什么要再变一次](notes/color/cielab-and-delta-e.md)
- [sRGB：传递函数与 8 位量化的代价](notes/color/srgb-and-quantization.md)
- [色彩管理：白点适配与 ICC 的基本逻辑](notes/color/color-management.md)
- [CMYK 的色彩计算：为什么不能像 RGB 那样算](notes/color/cmyk-color-computation.md)

**分支：半色调**

- [连续调与半色调](notes/halftone/continuous-tone-and-halftone.md)
- [AM 网点与 FM 网点](notes/halftone/am-and-fm-screening.md)
- [网点角度与莫尔条纹](notes/halftone/screen-angles-and-moire.md)
- [网点扩大](notes/halftone/dot-gain.md)
- [数字半色调](notes/halftone/digital-halftoning.md)
- [CMYK 的 GCR 与 UCR](notes/halftone/cmyk-gcr-ucr.md)

## 代码

每个示例一个目录，写清依赖、入口和运行方式，关键步骤注释对应笔记里的概念。

细则见 [`code/README.md`](code/README.md)。

## 许可

MIT，见 [LICENSE](LICENSE)。
