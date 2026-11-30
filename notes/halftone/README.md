# 半色调（halftone）

用有限的油墨或像素去近似连续调图像。这是本仓库的重点。

这里放：网点生成、调幅/调频加网、网角与龟纹、抖动算法，以及它们和印刷、显示的关系。

## 计划写的主题

- 连续调与半色调：空间频率、网目线数（lpi）、可分辨的灰度级数
- 调幅（AM）网点：网点形状、网角、龟纹（moiré）
- 调频（FM）网点与混合加网
- 抖动算法：阈值矩阵（Bayer）、误差扩散（Floyd–Steinberg）
- 网点扩大（dot gain）与油墨覆盖率

计划里的条目写完就在 `notes/` 里建对应文件，并在下面的列表里补链接。

## 已有笔记

- [连续调与半色调](continuous-tone-and-halftone.md)：为什么要半色调；网点覆盖率、网目线数、分辨率与灰阶级数的换算
- [AM 网点与 FM 网点](am-and-fm-screening.md)：调幅/调频的区别、优缺点，以及与数字抖动的对应
- [网点角度与莫尔条纹](screen-angles-and-moire.md)：四色网角、玫瑰纹、龟纹的成因
- [网点扩大](dot-gain.md)：TVI 的定义、物理与光学成因、ISO 12647-2 参考值、补偿曲线
- [数字半色调](digital-halftoning.md)：Bayer 有序抖动、Floyd–Steinberg 误差扩散，附实测覆盖率与对照图
- [CMYK 里与半色调相关的处理：GCR 与 UCR](cmyk-gcr-ucr.md)：灰色成分、黑版生成、总墨量
