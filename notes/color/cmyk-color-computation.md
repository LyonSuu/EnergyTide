# CMYK 的色彩计算：为什么不能像 RGB 那样算

半色调那边讲的是工艺侧（[GCR/UCR](../halftone/cmyk-gcr-ucr.md)）。这篇讲计算侧：给定一组 CMYK，怎么算出它的颜色；以及反过来的问题为什么是个病态问题。

核心结论先说：**CMYK 是四维，颜色是三维。这不是"多了一个多余参数"，而是这个映射天生多对一。** 少掉的那一维，就是黑版生成策略。

## 一、为什么不能 C = 1 − R

RGB 显示器是加色，CMYK 印刷是减色，所以直觉上会想：

$$C = 1 - R,\quad M = 1 - G,\quad Y = 1 - B$$

这个式子**不能用**，原因是多层的：

1. **油墨不理想**：真实油墨的吸收带互相重叠，青墨不只吸红、也吸一些绿和蓝。
2. **叠印不是相乘**：第二个墨印在第一个墨上，是印在墨膜上而不是纸上，转移率和吸收都变了。
3. **网点不是连续层**：半色调是网点，光在纸内散射、网点边缘有光学效果（见[网点扩大](../halftone/dot-gain.md)）。
4. **四色不是三色**：加了 K 之后，同样的 C/M/Y 配不同 K，颜色不同。

所以 CMYK → 颜色必须用**实测的模型或实测的表**，不能靠公式推。

## 二、Neugebauer 方程：把网点当概率

思路很直接：半色调印刷时，一个微小区域内可能落在 8 种状态之一（三色）或 16 种（四色）。每种状态有各自的反射光谱。宏观反射率就是这些状态的**面积加权平均**。

### Demichel 权重

设 C、M、Y 的网点覆盖率分别为 $c, m, y$，假设各色版的网点分布独立，那么每个状态出现的概率是：

| 状态 | 权重 |
| --- | --- |
| 纸白 | $(1-c)(1-m)(1-y)$ |
| 只有 C | $c(1-m)(1-y)$ |
| 只有 M | $(1-c)m(1-y)$ |
| 只有 Y | $(1-c)(1-m)y$ |
| C+M | $cm(1-y)$ |
| C+Y | $c(1-m)y$ |
| M+Y | $(1-c)my$ |
| C+M+Y | $cmy$ |

这 8 项相加恒等于 1。加 K 就是 16 项，把每个权重再乘 $(1-k)$ 或 $k$。

这套权重叫 **Demichel 方程**。

### Neugebauer 方程

$$\mathbf{R}(\lambda) = \sum_{i=1}^{8\ (\text{或 }16)} w_i \mathbf{R}_i(\lambda)$$

$\mathbf{R}_i$ 是第 $i$ 种状态（叠印组合）实测的反射光谱，$w_i$ 是上面的权重。

这就是 Neugebauer 方程（1937）。注意它没有任何"物理第一性"的成分，是一个**半经验模型**：假设网点独立、假设反射率可线性加权。这两条都有近似。

### 加 Yule–Nielsen 修正

线性加权忽略了光在纸内的横向散射（光学网点扩大）。Yule–Nielsen 的做法是先取 $1/n$ 次幂再加权：

$$\mathbf{R}(\lambda)^{1/n} = \sum_i w_i \mathbf{R}_i(\lambda)^{1/n}$$

$n$ 是可调参数（见[网点扩大](../halftone/dot-gain.md)里 Yule–Nielsen 的来源）。这就是 **YNSN**（Yule–Nielsen Spectral Neugebauer），是很多分色软件和论文里的基准模型。

## 三、四维到三维：自由度去哪了

这是计算侧最核心的一点。

CMYK 有 4 个参数，颜色只有 3 个维度。所以映射

$$f: (c, m, y, k) \mapsto (L^*, a^*, b^*)$$

是**四维空间到三维空间**的映射。它的雅可比矩阵是 3×4，秩最多 3，所以每一处都至少有一个方向是"不变色"的。

在数学上，这跟[光谱到三刺激值](spectrum-to-tristimulus.md)那篇的结构完全一样：3×N 矩阵零空间 78 维，这里 3×4 雅可比零空间至少 1 维。区别只是维度小得多，而且那一维**是有物理意义的**：它就是黑版生成的方向。

实测（见代码第 2 节）：在中调 (0.4, 0.4, 0.4, 0.2) 处，雅可比奇异值为 75.57 / 45.37 / 39.18，秩 3，零空间 1 维。换几个位置测，结论一样。

**必须说清一个限制**：这个零空间是**局部**的。雅可比是线性化，只在一小步内保证颜色不变。实测沿零空间方向走：

| 步长 | ΔLab | TAC 变化 |
| --- | --- | --- |
| 0.005 | 0.00017 | −0.58% |
| 0.02 | 0.00281 | −2.34% |
| 0.10 | 0.07035 | −11.69% |
| 0.20 | 0.28221 | −23.38% |

ΔLab 大致随步长平方增长，是二阶效应。所以准确的说法是：**局部存在颜色几乎不变的方向**，走远了一定会偏色——这正是实际 GCR 要用工艺参数控制偏差的原因。

沿着这个方向走，颜色近似不变，但**总墨量变**。这就是 GCR 能存在的原因：同一个颜色可以用不同的墨量组合印出来，挑哪个是工艺决策，不是数学决策。

反过来说，从 Lab 反求 CMYK 是**病态问题**（ill-posed）：解不唯一。任何分色算法都必须额外加约束才能定解，常见的约束就是：

- 固定 K 曲线（先按 GCR 策略给出 K，再解 CMY）
- 最小总墨量
- 平滑性、单调性
- 色域内/外的处理策略

## 四、色域：形状比 RGB 怪

CMYK 的色域不是三角形，而是一个更复杂的立体，原因：

- **TAC 上限**：总墨量受工艺限制（涂布纸常见 300%–340%），这把色域在暗部削掉一块
- **K 的非线性**：K 的加入方式和 CMY 不等价，色域边界不是平面
- **油墨特性**：四色油墨的吸收带不同，色域在某些方向突出、某些方向凹陷
- **纸张**：同一个 profile 换纸就不成立

所以 CMYK 的色域**不是凸的**，也不能简单用"是不是在里面"来判断，得靠 profile 里的实测表。

## 五、和 ICC 的关系

接上一篇[色彩管理](color-management.md)：

- CMYK 设备的 profile 是**输出设备 profile**
- 它有 A2B 表（设备 CMYK → PCS）和 B2A 表（PCS → 设备 CMYK）
- B2A 表里就编码了 black generation 策略——**不同厂商的 profile，B2A 的 K 生成逻辑不同**
- 所以同一个 Lab 值，用不同 profile 转出来的 CMYK 可以差很多，而印出来"应该"看起来一样

这就是为什么"转成 CMYK"不是一个确定的操作，必须指定 profile 和渲染意图。

## 六、小结

- CMYK→颜色不能用 $1-R$ 之类的公式，必须用实测模型或表
- Neugebauer 方程把半色调网点当概率加权，Demichel 给权重；YNSN 加 $1/n$ 修正是目前的基准
- CMYK 是四维、颜色是三维，3×4 雅可比秩最多 3，所以**局部总有一个近似不变色的方向**
- 那个方向就是黑版生成；沿着它走颜色近似不变、总墨量变 → GCR 的数学根源（但零空间是局部的，走远会偏色）
- Lab→CMYK 是病态问题，必须额外约束（K 曲线、最小墨量等）才能定解
- CMYK 色域非凸，受 TAC 和油墨特性影响；不同 profile 的 K 策略不同

## 可运行的验证

[`code/color/cmyk-neugebauer/verify.py`](../../code/color/cmyk-neugebauer/verify.py)：

1. 实现 Demichel 权重与 Neugebauer 方程，验证权重和为 1
2. 算 CMYK→Lab 的数值雅可比，做 SVD，确认秩为 3、零空间维数 ≥ 1
3. 沿零空间方向走，验证 Lab 基本不变而总墨量显著变化

```bash
cd code/color/cmyk-neugebauer
pip install -r requirements.txt
python verify.py
```

注意：脚本里的油墨光谱是**合成的示意数据**，只用来验证数学结构，不代表任何真实油墨的数值。

## 出处与待核实

**已核实**

- Neugebauer 方程的形式与 8/16 项结构：H. E. J. Neugebauer, "Die theoretischen Grundlagen des Mehrfarbendruckes", *Zeitschrift für wissenschaftliche Photographie*, 36, 73–89, 1937
- Demichel 权重形式：Demichel, 1924；现代表述见 Kang, *Digital Color Halftoning*
- Yule–Nielsen 修正与 $1/n$ 加权：Yule & Nielsen, *TAGA Proceedings*, 1951
- 四维设备空间到三维色彩空间是多对一映射：由维数直接可得
- ICC 输出设备 profile 含 A2B / B2A 两类表、black generation 编码在转换中：ICC.1:2010 规范结构

**待核实**

- "涂布纸 TAC 常见 300%–340%" 是行业经验区间，不同标准与厂商不同，正式引用需查具体工艺标准（半色调那篇已标过同样的待核实）。
- Neugebauer 的"网点独立"假设在实际印刷中不严格成立（网点重叠、trapping 会破坏独立性），本文只说明假设存在，未量化偏差。
- 各厂商 profile 的 black generation 具体算法不公开，本文只说明"不同 profile 不同"，未给出具体差异数值。

**参考**

- Neugebauer, H. E. J. "Die theoretischen Grundlagen des Mehrfarbendruckes", *Zeitschrift für wissenschaftliche Photographie*, 36, 73–89, 1937
- Yule, J. A. C.; Nielsen, W. J. "The penetration of light into paper and its effect on halftone reproduction", *TAGA Proceedings*, 1951
- Kang, H. R. *Digital Color Halftoning*, IEEE Press / SPIE Press, 1999（Demichel 与 Neugebauer）
- Sharma, G. *Digital Color Imaging Handbook*, CRC Press, 2003（分色与色域映射的工程视角）
- ICC.1:2010, *Image technology colour management — Architecture, profile format, and data structure*
- Field, G. G. *Color and Its Reproduction*, GATF Press（工艺侧）
