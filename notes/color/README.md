# 色彩空间

光的一个下游分支：光谱怎么被压成颜色，颜色又怎么被数值化。

这一层建立在「光」之上。光谱是无穷维，颜色是 3 维，中间那步有损压缩就是这里要讲的东西。

根层见 [`notes/light/`](../light/)。

## 收录范围

CIE XYZ 与色度坐标、CIELAB、sRGB 与广色域、CMYK，以及色差公式。

## 已有笔记

- [从光谱到三刺激值：那条链断在哪](spectrum-to-tristimulus.md)：视锥为什么给出 3 维、Grassmann 定律、CIE XYZ 的来历、3×N 矩阵的零空间与同色异谱
- [CIELAB 与色差：为什么要再变一次](cielab-and-delta-e.md)：XYZ 为什么不均匀、Lab 的立方根压缩、ΔE76/94/00 三代色差

## 计划写的主题

- sRGB 传递函数与 8 位量化的代价
- 屏幕 RGB 与印刷 CMYK 的差别（色域、加法/减法混色）
- 同色异谱的进一步讨论：观察者差异、光源依赖性
- 色彩管理：白点适配与 ICC 的基本流程

## 对应代码

- [`code/color/spectrum-to-xyz/`](../../code/color/spectrum-to-xyz/) — 验证 3×N 矩阵的零空间与同色异谱
- [`code/color/cielab-delta-e/`](../../code/color/cielab-delta-e/) — Lab 换算与三个色差公式（ΔE00 用官方测试数据校验）
