# EnergyTide

色彩与图像的学习记录。重点在 **halftone（半色调）**，也会涉及色彩空间、印刷与显示、图像处理。

笔记和代码放在一起：笔记讲清楚概念，能验证的就在 `code/` 里配一段能跑的代码，代码注释里标明它对应哪篇笔记的哪个概念。

> Is color caused by energy fluctuations？

## 目录

| 路径 | 放什么 |
| --- | --- |
| [`notes/`](notes/) | 学习笔记，一篇 Markdown 讲一个主题 |
| [`notes/halftone/`](notes/halftone/) | 半色调：网点、抖动、加网、网角、龟纹 |
| [`notes/color/`](notes/color/) | 色彩空间与色彩科学 |
| [`notes/imaging/`](notes/imaging/) | 图像处理、显示与印刷 |
| [`code/`](code/) | 可运行代码，按主题分目录，和 `notes/` 对应 |

## 笔记

- 一篇讲一个主题，文件名用 `kebab-case`，按主题放子目录。
- 概念先说清楚再举例；能验证的配一段可运行代码。
- 算法、公式、参数、标准要标出处（论文、标准编号、权威文档）。
- 暂时核不实的，直接标「待核实」。

细则见 [`notes/README.md`](notes/README.md)。

## 代码

每个示例一个目录，写清依赖、入口和运行方式，关键步骤注释对应笔记里的概念。

细则见 [`code/README.md`](code/README.md)。

## 许可

MIT，见 [LICENSE](LICENSE)。
