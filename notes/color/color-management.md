# 色彩管理：白点适配与 ICC 的基本逻辑

前面几篇把颜色从光谱压到了 Lab，Lab 是绝对的、与设备无关的。这篇回答工程上的最后一道坎：**同一组数字，在不同设备上怎么保证看起来一样。**

答案是色彩管理。它的核心不是"把颜色算准"，而是"把颜色搬运对"。

## 一、问题从哪来

同一个 RGB 三元组 (200, 100, 50)，在显示器、投影仪、打印机上是三种颜色。因为：

- 设备的原色不同（色域不同）
- 设备的白点不同
- 设备的传递函数不同

没有色彩管理时，数字被**直接**送到设备，等于假设所有设备一样。它们不一样。

## 二、核心思路：经过一个设备无关空间

色彩管理的基本架构（ICC 就是这么设计的）：

```
设备 A 的数值 --(设备 A 的 profile)--> PCS --(设备 B 的 profile)--> 设备 B 的数值
```

**PCS**（Profile Connection Space）是中间那个设备无关空间。ICC 规范规定 PCS 是 **CIEXYZ** 或 **CIELAB**，统一用 **D50** 白点。

注意这里是 D50，不是 sRGB 常用的 D65。这是一个必须记住的点：**ICC 的 PCS 固定 D50**。

所以一次完整转换通常是：

1. 设备 A 数值 → 用 A 的 profile 反查 → 线性化后得到 XYZ（相对其白点）
2. **色适应变换（CAT）**：把白点从 A 的调到 D50
3. 在 PCS 里（D50 XYZ 或 Lab）
4. **色域映射**：如果超出设备 B 的色域，需要处理
5. 色适应：D50 调到 B 的白点
6. 用 B 的 profile 正向查 → 设备 B 数值

## 三、白点适配：为什么要做，怎么做

### 为什么

人眼有**色适应**。一张白纸在日光下和在白炽灯下，你都会觉得它是白的，尽管进入眼睛的光谱差很多。

如果色彩管理只按绝对 XYZ 搬运，那么一张在 D65 下拍的白纸，送到 D50 的印刷环境里，会偏蓝。色适应变换就是在模拟眼睛的这个补偿。

### 怎么做

核心是把"白点"也当作一个颜色来变换。方法有好几种，常用的是 **von Kries** 型，即分别对三个锥体通道独立缩放：

设源白点 XYZ 为 $\mathbf{w}_s$，目标白点为 $\mathbf{w}_d$，通过一个锥体响应矩阵 $M$ 转到锥体空间：

$$\mathbf{c}_s = M\mathbf{w}_s, \quad \mathbf{c}_d = M\mathbf{w}_d$$

对任意颜色 $\mathbf{v}$：

$$\mathbf{v}' = M^{-1}\,\mathrm{diag}\!\left(\frac{\mathbf{c}_d}{\mathbf{c}_s}\right) M\,\mathbf{v}$$

不同的 $M$ 就是不同的 CAT：

| 方法 | 锥体矩阵来源 | 说明 |
| --- | --- | --- |
| XYZ Scaling | 单位阵 | 最简单，三个通道直接缩放，效果差 |
| Bradford | 实测拟合 | ICC 推荐，最常用 |
| CAT02 | CIECAM02 模型 | 色彩外观模型的一部分 |
| CAT16 | 改进版 | 近年提出，修正 CAT02 的一些问题 |

**Bradford** 是 ICC 规范和多数软件的默认。它不是一个理论推导的结果，而是从实验数据拟合出来的——这点要清楚。

## 四、色域映射：最难的部分

白点可以对，但色域对不齐。sRGB 的绿表示不了打印机 CMYK 的某些绿，反之亦然。

处理方式叫 **rendering intent**（渲染意图），ICC 定义了四种：

| 意图 | 做法 | 用在哪 |
| --- | --- | --- |
| 感知（Perceptual） | 整体压缩，保持相对关系 | 照片 |
| 相对色度（Relative Colorimetric） | 色域内不动，域外裁剪，白点对齐 | 商标、专色 |
| 绝对色度（Absolute Colorimetric） | 色域内不动，白点也保留 | 打样、模拟 |
| 饱和度（Saturation） | 优先保饱和度 | 图表、商业图形 |

关键区别在**色域外怎么办**：

- 相对色度：直接裁剪到边界，色域内完全不变
- 感知：整条色域曲线一起压缩，色域内也变，但过渡自然

这两种没有哪个"更对"，是取舍。**同一张图用不同意图转换，结果不同**，这是必须知道的。

## 五、一个诚实的边界

色彩管理能保证的，比很多人以为的少。

**它管不了**：

- 不同观察者的差异（标准观察者只是个平均）
- 同色异谱：两个光谱匹配的样品，换个光源可能就不匹配了
- 极端观察条件（极暗、极亮、极小视角）
- 材质与纹理带来的感知差异

**它能管**：

- 设备之间的数值搬运，在**指定观察条件**下尽量一致
- 把色域外的颜色用可控的方式处理掉

所以"这张图在什么设备上都一样"是做不到的。能做到的是"在符合规范的条件下，差异被控制在一定范围内"。

## 六、小结

- 色彩管理的架构是：设备数值 → profile → PCS（D50）→ profile → 设备数值
- PCS 固定 D50，而 sRGB 用 D65，中间必须做色适应
- 色适应最常用 Bradford，它是拟合出来的，不是理论推导
- 色域映射靠 rendering intent，四种意图对应不同取舍
- 色彩管理管数值搬运，管不了观察者差异和同色异谱

## 可运行的验证

[`code/color/white-point-adaptation/verify.py`](../../code/color/white-point-adaptation/verify.py) 做两件事：

1. 实现 Bradford 与 XYZ Scaling 两种 CAT，对同样的颜色做 D65→D50，比较结果差异
2. 验证 CAT 的基本性质：源白点经过变换应该精确落到目标白点

```bash
cd code/color/white-point-adaptation
pip install -r requirements.txt
python verify.py
```

## 出处与待核实

**已核实**

- ICC 规范规定 PCS 为 CIEXYZ 或 CIELAB、白点 D50：ICC.1:2010（Profile version 4.3.0.0）正文
- 四种 rendering intent 的定义：同 ICC 规范
- Bradford 变换矩阵：Lam, A. K. "Metamerism and colour constancy", PhD thesis, University of Bradford, 1985；在 ICC 规范与多篇色彩管理文献中被采用
- CAT02：CIE 159:2004, *A Colour Appearance Model for Colour Management Systems: CIECAM02*
- von Kries 型色适应的基本形式：von Kries, 1902；现代表述见 Fairchild, *Color Appearance Models*

**待核实**

- CAT16 的具体提出文献与矩阵数值，本文只提到名字，未展开。需要时应查 Li et al. 2017 (*Color Research & Application*) 原文。
- 各 rendering intent 在具体软件中的实现细节存在差异，本文描述的是 ICC 规范层面的定义，不代表某个具体实现的全部行为。
- 「感知意图整体压缩」的具体压缩曲线由各厂商的 profile 决定，规范只给了约束，不是唯一公式。这一点很容易被误当成标准算法。

**参考**

- ICC.1:2010, *Image technology colour management — Architecture, profile format, and data structure*（Profile version 4.3.0.0）
- Fairchild, M. D. *Color Appearance Models*, 3rd ed., Wiley, 2013
- Lam, A. K. "Metamerism and colour constancy", PhD thesis, University of Bradford, 1985
- CIE 159:2004, *A Colour Appearance Model for Colour Management Systems: CIECAM02*
- Sharma, G. *Digital Color Imaging Handbook*, CRC Press, 2003（白点适配与色域映射的工程视角）
