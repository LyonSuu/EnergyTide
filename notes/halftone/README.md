# 半色调（halftone）

光的一个下游分支：用有限的油墨或像素去近似连续调图像。

## 在仓库里的位置

这是从「光」分出去的一条支线，不是根：

```
光（能量在波长与时间的分布）
└── 半色调    用一个区域内「有墨/无墨」的面积比例近似连续灰阶
```

它依托的是视觉的空间平均——眼睛在正常观看距离下会把细密的黑白点糊成一个灰调。这一步发生在「光谱到感知」那段里，是这条链上最能动手脚的地方。

根层见 [`notes/light/`](../light/)。

## 收录范围

- 网点生成、调幅（AM）/调频（FM）加网
- 网角与龟纹
- 抖动算法
- 网点扩大与油墨覆盖率
- 与印刷、显示的关系

## 已有笔记

- [连续调与半色调](continuous-tone-and-halftone.md)：为什么要半色调；网点覆盖率、网目线数、分辨率与灰阶级数的换算
- [AM 网点与 FM 网点](am-and-fm-screening.md)：调幅/调频的区别、优缺点，以及与数字抖动的对应
- [网点角度与莫尔条纹](screen-angles-and-moire.md)：四色网角、玫瑰纹、龟纹的成因
- [网点扩大](dot-gain.md)：TVI 的定义、物理与光学成因、ISO 12647-2 参考值、补偿曲线
- [数字半色调](digital-halftoning.md)：Bayer 有序抖动、Floyd–Steinberg 误差扩散，附实测覆盖率与对照图
- [CMYK 里与半色调相关的处理：GCR 与 UCR](cmyk-gcr-ucr.md)：灰色成分、黑版生成、总墨量

## 还想写的

- 网点形状（圆形、方形、链形）对中间调和扩大行为的影响
- 蓝噪声掩膜与 FM 网点的频谱特征
- 显示端的关注点：像素密度、子像素排布

## 对应代码

- [`code/halftone/digital-halftoning/`](../../code/halftone/digital-halftoning/) — Bayer 与 Floyd–Steinberg 的最小实现
