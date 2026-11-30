# EnergyTide

> Is color caused by energy fluctuations？

这是仓库最初的问题，也是它要追的东西。

但这个问题的根不在颜色上——**在光上**。颜色只是光的一个下游分支，不是主干。

光携带能量；能量按波长和时间分布，这个分布形态像潮汐。EnergyTide 描述的就是这一层：光本身。颜色、成像、照明、显示，都是从它身上各自取走一部分属性的下游分支。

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

## 目录

| 路径 | 放什么 |
| --- | --- |
| [`notes/light/`](notes/light/) | 根层：光本身——光谱、相干、偏振、传播 |
| [`notes/color/`](notes/color/) | 分支：颜色感知与色彩空间 |
| [`notes/halftone/`](notes/halftone/) | 分支：用有限油墨近似连续调 |
| [`notes/imaging/`](notes/imaging/) | 分支：图像处理、显示与印刷（待写） |
| [`notes/assets/`](notes/assets/) | 笔记用的图片 |
| [`code/`](code/) | 可运行代码，目录结构跟 `notes/` 对应 |

## 笔记

**根层：光**（3 篇）

- [光：能量在波长上的分布](notes/light/light-as-energy-distribution.md) — 光是电磁场；能量不能描述光，光谱才能；维度论证
- [光谱：能量在波长上怎么分配](notes/light/spectral-power-distribution.md) — SPD、三种来源、被物质改写
- [叠加：场可加，能量不可加](notes/light/superposition.md) — 交叉项、相干与非相干、光与光不产生新频率

**分支：颜色**（5 篇，按阅读顺序）

- [从光谱到三刺激值：那条链断在哪](notes/color/spectrum-to-tristimulus.md) — 视锥给 3 维、Grassmann 定律、XYZ 的来历、3×N 零空间
- [CIELAB 与色差：为什么要再变一次](notes/color/cielab-and-delta-e.md) — xy 不均匀、立方根压缩、ΔE76/94/00
- [sRGB：传递函数与 8 位量化的代价](notes/color/srgb-and-quantization.md) — 分段传递函数、暗部色带、色域三角形
- [色彩管理：白点适配与 ICC 的基本逻辑](notes/color/color-management.md) — PCS 为什么是 D50、Bradford、四种渲染意图
- [CMYK 的色彩计算：为什么不能像 RGB 那样算](notes/color/cmyk-color-computation.md) — Neugebauer、四维到三维、零空间与黑版生成

**分支：半色调**（6 篇）

- [连续调与半色调](notes/halftone/continuous-tone-and-halftone.md) — 网点覆盖率、网目线数、灰阶级数换算
- [AM 网点与 FM 网点](notes/halftone/am-and-fm-screening.md) — 调幅/调频的区别与对应
- [网点角度与莫尔条纹](notes/halftone/screen-angles-and-moire.md) — 四色网角、玫瑰纹、龟纹
- [网点扩大](notes/halftone/dot-gain.md) — TVI 定义、成因、补偿
- [数字半色调](notes/halftone/digital-halftoning.md) — Bayer 有序抖动、Floyd–Steinberg
- [CMYK 的 GCR 与 UCR](notes/halftone/cmyk-gcr-ucr.md) — 工艺侧的黑版生成（计算侧见上面颜色分支）

## 代码

每个示例一个目录，写清依赖、入口和运行方式。依赖统一是 `numpy`（+ `Pillow` 用于出图），没有引入新框架。

| 目录 | 验证什么 |
| --- | --- |
| [`code/light/superposition/`](code/light/superposition/) | 场可加、能量不可加；光谱无穷维 vs 总能量 1 维；同色异谱 |
| [`code/color/spectrum-to-xyz/`](code/color/spectrum-to-xyz/) | 3×N 色匹配矩阵的秩与零空间（78 维）；色度图 |
| [`code/color/cielab-delta-e/`](code/color/cielab-delta-e/) | Lab 换算、xy 不均匀性、ΔE76/94/00（ΔE00 用 Sharma 2005 数据校验） |
| [`code/color/srgb-quantization/`](code/color/srgb-quantization/) | 精确 sRGB 传递函数 vs gamma 2.2、量化步长、色域判定 |
| [`code/color/white-point-adaptation/`](code/color/white-point-adaptation/) | Bradford vs XYZ Scaling 的 D65→D50 色适应 |
| [`code/color/cmyk-neugebauer/`](code/color/cmyk-neugebauer/) | Demichel 权重、CMYK→Lab 雅可比零空间（油墨光谱为示意数据） |
| [`code/halftone/digital-halftoning/`](code/halftone/digital-halftoning/) | Bayer 与 Floyd–Steinberg 实现，覆盖率自检 |

运行方式见各自目录的 `README.md`。以其中一个为例：

```bash
cd code/color/spectrum-to-xyz
pip install -r requirements.txt
python verify.py
```

## 写法约定

- 一篇讲一个主题，文件名 `kebab-case`，按层放子目录。
- 概念先说清楚再举例；能验证的配一段可运行代码，代码注释里标明对应文中的哪一节。
- 算法、公式、参数、标准要指出处。每篇末尾分「已核实 / 待核实」两栏，拿不准的明确标出来，不编。
- 报实测数字时说清测量条件；引用别人的数字和本仓库跑出来的数字分开写。

细则见 [`notes/README.md`](notes/README.md) 和 [`code/README.md`](code/README.md)。

## 许可

MIT，见 [LICENSE](LICENSE)。
