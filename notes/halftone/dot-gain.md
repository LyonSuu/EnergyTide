# 网点扩大（dot gain）

设计文件上写 50% 的灰，印出来却是 60% 多——这就是**网点扩大**。这篇回答它是什么、为什么会发生、标准里的参考值是多少，以及怎么补偿。

## 定义

**网点扩大**（dot gain），现在的标准术语叫**阶调值增加**（TVI, Tone Value Increase）：

$$\text{TVI}(\%) = \text{印刷实测网点面积}(\%) - \text{原稿/印版标称网点面积}(\%)$$

注意几点：

- 它是**网点面积**的差，不是"颜色变深了多少"；
- 用密度计或分光密度计测，按 ISO 5-x 系列（密度测量）和 ISO 13655（光谱测量条件）的规范测；
- 不同纸张、不同线数、不同墨量下差别很大，所以标准里按纸张类型分档给参考值。

## 两个成因

**1. 物理性（机械）扩大**

油墨在压力下被挤压，从网点边缘向外铺开；纸张吸墨、橡皮布转移、润版液都会影响。这是最主要的部分，随墨量、压力、纸面粗糙度变化。

**2. 光学性扩大**

光进入纸张后横向散射，再反射出来，使网点"看起来"比实际大。白纸和黑点交界处尤其明显。

经典的处理模型是 **Yule–Nielsen** 修正：把各网点区域的反射率不是线性加权，而是按 $1/n$ 次幂加权后再合成，

$$R_{\text{total}}^{1/n} = \sum_i a_i \, R_i^{1/n}$$

其中 $a_i$ 是第 $i$ 个区域（墨、纸）的面积比，$R_i$ 是它的反射率，$n$ 是 Yule–Nielsen 因子（和纸张散射特性有关，常取 1–2 之间）。$n=1$ 就退化成简单的面积加权，即忽略光学扩大。

## 标准里的参考值

ISO 12647-2 针对胶印给出了 TVI 目标值。以 2004 版 + Amd.1:2007 的表格为例（50% 网点处的目标增加量）：

| 纸张类型 | CMY 的 TVI | K 的 TVI |
| --- | --- | --- |
| 1、2 类（涂布纸） | 14% | 17% |
| 3 类（轻涂/SC） | 17% | 20% |
| 4、5 类（非涂布纸） | 20% | 22% |

换算成实测网点面积：涂布纸上 50% 的网点，实际印出约 **64.3%**（CMY）和 **67.0%**（K）。

这也是为什么默认的 CMYK 色彩配置文件（比如 ISO Coated v2）放到没做补偿的机器上会偏深——那些配置里已经包含了标准条件下的网点扩大。

> 注意：ISO 12647-2 后来出了 2013 版，TVI 的表述与目标值有调整。上面这张表是我能核到出处的 2004/Amd1:2007 版本数据；如果要对标 2013 版，需要再查标准正文——这条标**待核实**。

## 怎么补偿

印刷厂会做**网点补偿曲线**（tone curve / TVI compensation）：

1. 印一条阶梯梯尺（0–100% 若干级），测每级的实际网点面积；
2. 对比目标曲线，得到每一级的偏差；
3. 在 RIP 里给 C/M/Y/K 各建一条反向修正曲线，让"印出来 = 想要的"。

这和在 Photoshop 里调曲线不同：这里动的是**印版上的网点大小**，不是图像像素值。

## 和半色调类型的关系

- **AM 网点**：中间调网点连成一片，扩大最明显；高光和暗部（网点极小或极接近实地）扩大趋于饱和；
- **FM 网点**：单点小、边缘多，总量上扩大通常更明显，但分布随机，测"网点面积"本身就更难，一般直接用色度/密度控制；
- **数字打印（喷墨/激光）**：没有印版和橡皮布，扩大机理不同，通常用"点增益"或直接做色彩特性化（ICC）来处理，不必套用胶印的 TVI 目标。

## 小结

- TVI = 实测网点面积 − 标称网点面积，是面积差不是色差；
- 成因分物理（油墨挤压铺展）和光学（纸张内散射），后者用 Yule–Nielsen 的 $1/n$ 模型描述；
- ISO 12647-2（2004/Amd1:2007）50% 处的目标：涂布纸 14%（CMY）/17%（K），非涂布纸 20%/22%；
- 补偿靠印阶梯梯尺 + RIP 里的反向网点曲线，改的是印版，不是像素值。

## 待核实

- ISO 12647-2:2013 版的 TVI 目标值与表述。本文引用的是 2004/Amd.1:2007 表格，未核对 2013 版正文。

## 出处

- ISO 12647-2:2004 / Amd.1:2007，*Graphic technology — Process control for the production of halftone colour separations, proof and production prints — Part 2: Offset lithographic processes*，Table 5（TVI 目标值与容差）。参考转载：[Production Parameters and their Tolerances (PDF)](https://www.typos.cz/files/dateien/typos/GTC/Production%20Parameters%20and%20their%20Tolerances.pdf)
- 50% 网点实测值 64.3% / 67.0%：Sächsisches Institut für die Druckindustrie 的阶调值对照表，[sid_farbhelfer.pdf](http://www.sidleipzig.de/download/sid_farbhelfer.pdf)
- Yule, J. A. C.; Nielsen, W. J. "The penetration of light into paper and its effect on halftone reproduction." *TAGA Proceedings*, 1951.（Yule–Nielsen 效应）
- Field, G. G. *Color and Its Reproduction*. GATF Press.（网点扩大与密度控制的工艺说明）
