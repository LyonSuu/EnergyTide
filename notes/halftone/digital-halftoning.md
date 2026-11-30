# 数字半色调：有序抖动与误差扩散

印刷里的半色调到了数字图像里，问题变成：给定一张 8 bit 灰度图，怎么只用黑/白两个值把它表现出来？这篇讲两种最常用的做法，并用仓库里的代码实测验证。

做法统称**数字半色调**（digital halftoning），工程上常叫**抖动**（dithering）。主要两派：

- **有序抖动**（ordered dithering）：预设阈值矩阵，逐点比较，等价于数字版 AM 网点；
- **误差扩散**（error diffusion）：逐点量化，把误差摊给邻居，点分布随机，接近 FM。

## 一、有序抖动（Bayer 矩阵）

思路很朴素：把整幅图铺上一张 $n \times n$ 的阈值矩阵，像素值大于对应位置的阈值就出白点，否则出黑点。

$$b(x,y) = \begin{cases} 255, & v(x,y)/255 \ge t(x,y) \\ 0, & \text{否则} \end{cases}, \qquad t(x,y) = \frac{M[i][j] + 0.5}{n^2}$$

矩阵 $M$ 里阈值的排布越均匀，用"黑点所占比例"表示灰度的误差就越小。

**Bayer 矩阵的递推构造**（Bayer, 1973）：

$$M_2 = \begin{bmatrix} 0 & 2 \\ 3 & 1 \end{bmatrix}, \qquad M_{2n} = \begin{bmatrix} 4M_n + 0 & 4M_n + 2 \\ 4M_n + 3 & 4M_n + 1 \end{bmatrix}$$

展开到 $4 \times 4$：

```
 0  8  2 10
12  4 14  6
 3 11  1  9
15  7 13  5
```

特点：周期性重复，所以在频谱上是离散的几条线（对应[网角](screen-angles-and-moire.md)的概念）；点子排列规则，看起来像印刷网点，但容易出现可见的网格纹理。

## 二、误差扩散（Floyd–Steinberg）

逐像素量化，记录"想显示的值"和"实际输出值"之间的误差，按权重摊给还没处理的邻居。

**Floyd–Steinberg（1976）** 的核：

```
        X   7/16
  3/16 5/16 1/16
```

（X 是当前像素，其余是摊给右、左下、下、右下的误差权重，和为 1。）

优点：局部平均灰度守恒得很好，不需要阈值矩阵，点分布是无周期的（频谱上呈蓝噪声）。

缺点：**方向性伪影**。因为误差总是往右下方摊，某些灰阶会出现斜向的"蠕虫"状纹理，而且扫描顺序会影响结果。常见的改良是蛇形扫描（serpentine）和更大的核。

其它经典核：Jarvis–Judice–Ninke（12/48）、Stucki、Sierra 系列，本质都是把误差摊给更大邻域、权重更平滑。

## 三、跑一遍看结果

代码在 [`code/halftone/digital-halftoning/dither.py`](../../code/halftone/digital-halftoning/dither.py)，只依赖 numpy 和 Pillow，运行说明见同目录 README。

```bash
cd code/halftone/digital-halftoning
python dither.py check                                          # 平坦灰阶自检
python dither.py demo --outdir ../../../notes/assets/halftone --prefix digital-halftoning
python dither.py dither in.png out.png --method fs               # 处理自己的图
```

### 自检：黑点比例能否忠实反映灰度

在 64×64 的平坦灰阶上分别跑两种算法，统计黑像素占比（期望值 = 1 − 灰阶/255）。下表是实际跑出来的：

| 灰阶 | 期望覆盖率 | Bayer 8×8 | Floyd–Steinberg |
| --- | --- | --- | --- |
| 0 | 1.000 | 1.000 | 1.000 |
| 32 | 0.875 | 0.875 | 0.879 |
| 64 | 0.749 | 0.750 | 0.751 |
| 128 | 0.498 | 0.500 | 0.499 |
| 192 | 0.247 | 0.250 | 0.244 |
| 224 | 0.122 | 0.125 | 0.117 |
| 255 | 0.000 | 0.000 | 0.000 |

两者在整体密度上都基本守恒；Bayer 的偏差是矩阵量化的固定偏差（$n^2$ 个格子只能表示 $n^2+1$ 级），误差扩散的偏差来自误差在图像边界被截断。

### 渐变对照

下面三张图由 `dither.py demo` 生成，输入是 0→255 的水平渐变。

![灰度渐变输入](../../assets/halftone/digital-halftoning-input.png)

Bayer 8×8 有序抖动：

![Bayer 8×8 有序抖动](../../assets/halftone/digital-halftoning-bayer8.png)

Floyd–Steinberg 误差扩散：

![Floyd–Steinberg 误差扩散](../../assets/halftone/digital-halftoning-fs.png)

### 放大看网点结构（25% 覆盖率，最近邻放大 2 倍）

Bayer：规则的网点栅格，点间距固定，就像 AM 网点。

![Bayer 网点结构](../../assets/halftone/digital-halftoning-zoom-bayer8.png)

Floyd–Steinberg：点分布随机，但能清楚看到斜向的条状纹理——这就是上面说的方向性伪影。

![Floyd–Steinberg 网点结构](../../assets/halftone/digital-halftoning-zoom-fs.png)

## 四、其它做法（了解即可）

- **蓝噪声掩膜 / void-and-cluster**（Ulichney, 1993）：预先生成一张点分布频谱集中在高频的阈值阵列，逐点比较。效果介于有序抖动和误差扩散之间，没有方向性伪影，现在很多 RIP 的 FM 网点就是这么做的；
- **迭代法 / DBS（Direct Binary Search）**：直接优化整幅二值图，让局部平均与原图最接近、同时频谱最"干净"，质量最好但慢，多用于离线/印刷打样；
- **点扩散抖动（clustered-dot）**：有意识把点聚成块，模拟传统网点，抗印刷不稳定。

## 小结

- 有序抖动 = 阈值矩阵 + 逐点比较，周期性、像 AM 网点；Bayer 矩阵可以用 $M_{2n}$ 递推构造；
- 误差扩散 = 逐点量化 + 误差摊给邻居，Floyd–Steinberg 核是 7/16、3/16、5/16、1/16，点分布随机但会有方向性伪影；
- 实测表明两者都能较好守恒局部灰度，差别在纹理结构；
- 蓝噪声掩膜、DBS 是质量更好的进阶做法，代价是计算量。

## 待核实

- Floyd–Steinberg 1976 论文的卷期页码（本文按 17(2): 75–77 记录，未核对原文）。

## 出处

- Bayer, B. E. "An optimum method for two-level rendition of continuous-tone pictures." *IEEE International Conference on Communications, Conference Record*, 1973, pp. 26-11–26-15.
- Floyd, R. W.; Steinberg, L. "An adaptive algorithm for spatial gray scale." *Proceedings of the Society for Information Display*, 1976, 17(2): 75–77.
- Ulichney, R. *Digital Halftoning*. MIT Press, 1987.
- Ulichney, R. "The void-and-cluster method for dither array generation." *Proc. SPIE* 1913, 1993.
- Jarvis, J. F.; Judice, C. N.; Ninke, W. H. "A survey of techniques for the display of continuous tone pictures on bilevel displays." *Computer Graphics and Image Processing*, 1976, 5(1): 13–40.
