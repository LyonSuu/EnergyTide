# CIELAB 与色差：为什么要再变一次

上一篇说到光谱被压成三个数（XYZ）。这篇回答接下来的问题：为什么有了 XYZ，还要再变换一次得到 Lab？以及"两个颜色差多少"这个量怎么定义。

## 一、XYZ 的问题是它不均匀

XYZ 和由它导出的 xy 色度图是**线性变换**的产物。线性意味着：相等的数值差，不对应相等的视觉差。

这不是猜测。MacAdam 在 1942 年做了实测：他让观察者围绕若干个中心色反复调色，直到刚好看出差别，把这些"刚可分辨"的边界连起来，得到一圈圈椭圆，叫 **MacAdam 椭圆**。

如果 xy 空间是感知均匀的，这些椭圆应该都是同样大小的圆。实际测出来的大小差很多倍——绿区大，蓝区小。

用本仓库的代码实测（固定 xy 步长 0.02、Y=50，在 xy 平面上扫一圈）：同样长的 xy 距离，换算成 ΔE76 从约 7.8 到约 25.4，**差了 3.2 倍**。这是在 Lab 空间里量的结果，而 MacAdam 椭圆是直接量的视觉阈值，两者量级不同、不能直接等同，但都指向同一个方向：xy 不均匀。

结论：**在 xy 里走相同距离，眼睛看到的差别可以相差很多倍。**

这就是为什么工程上不能直接在 XYZ 上算距离。

## 二、CIELAB 做了什么

CIE 在 1976 年给出两个"近似均匀"的空间，Lab（用于反射样品）和 Luv（用于自发光）。常用的 Lab 定义如下。

设 $X_n, Y_n, Z_n$ 是参考白点的三刺激值，令

$$f(t) = \begin{cases} t^{1/3}, & t > (6/29)^3 \\ \frac{1}{3}\left(\frac{29}{6}\right)^2 t + \frac{4}{29}, & \text{否则} \end{cases}$$

那么

$$L^* = 116 f(Y/Y_n) - 16$$
$$a^* = 500\left[f(X/X_n) - f(Y/Y_n)\right]$$
$$b^* = 200\left[f(Y/Y_n) - f(Z/Z_n)\right]$$

几个关键点：

- **立方根**：这是非线性压缩。XYZ 里亮部的差值被压小，暗部被放大，模拟了视觉对暗部更敏感。
- **线性段**：$(6/29)^3 \approx 0.008856$ 以下用线性函数接上，是为了让函数在 $t=0$ 附近导数有限（立方根在 0 处导数是无穷）。
- **L\* 与 Y 的关系**：$L^*=0$ 是黑，$L^*=100$ 是白（Y = Yn 时）。注意 $L^*$ 是亮度的感知近似，不是 Y 本身。
- **a\*、b\* 是色度轴**：a\* 从绿（负）到红（正），b\* 从蓝（负）到黄（正）。

参考白点必须指明。sRGB 用 D65、2° 观察者时，常见取值为

$$X_n = 95.047,\quad Y_n = 100.000,\quad Z_n = 108.883$$

换白点，所有 Lab 值都变。**Lab 值离开白点就没有意义**，这是初学者最容易漏掉的条件。

## 三、Lab 也不真的均匀

CIELAB 叫"近似均匀"，不是"均匀"。已知问题：

- **蓝紫区偏差**：蓝色区域的 ΔE 和视觉差别对不上，这是 ΔE00 出现的主要动因之一
- **没有考虑观察条件**：同样的色差，在纹理背景上和纯色块上感觉不同
- **局部不均匀**：整个空间不是等距嵌入的

所以 1976 之后又有了几代色差公式。

## 四、色差的三个版本

### ΔE*ab（1976，也叫 ΔE76）

最直接的定义，就是 Lab 空间里的欧氏距离：

$$\Delta E^*_{ab} = \sqrt{(\Delta L^*)^2 + (\Delta a^*)^2 + (\Delta b^*)^2}$$

简单、可加、但不符合视觉。它的历史价值在于第一次给了通用的量化尺度。

### ΔE94（CIE 116-1995）

引入了**权重**，让不同方向的差有不同的重要性：

$$\Delta E_{94} = \sqrt{\left(\frac{\Delta L^*}{k_L S_L}\right)^2 + \left(\frac{\Delta C^*_{ab}}{k_C S_C}\right)^2 + \left(\frac{\Delta H^*_{ab}}{k_H S_H}\right)^2}$$

其中 $S_L, S_C, S_H$ 是与位置相关的权重函数。把色差拆成明度、彩度、色相三个方向分别加权，这是关键一步。

### ΔE00（CIEDE2000，CIE 142-2001）

目前工业上最常用的。在 ΔE94 基础上加了：

- **色相旋转项** $R_T$：专门修蓝紫区的问题
- **明度/彩度/色相的非线性权重**：$S_L, S_C, S_H$ 的表达式更复杂
- **交叉项**：允许明度差和彩度差互相影响

公式长得多（十几个中间变量），但它是目前 CIE 推荐的工业色差标准之一。

**注意**：ΔE00 不是"最终答案"。CIE 也没有说它是唯一正确的。不同行业有各自的容差习惯，实际用哪个要看客户和标准约定。

## 五、一个必须说清的区别

**色差（color difference）不是色彩管理里的误差预算。**

ΔE 只回答"这两个颜色在某个空间里离多远"。它不告诉你：

- 这个差在具体观察条件下能不能被看出来（取决于照度、尺寸、背景、观察者）
- 这个差是不是可接受（取决于行业容差，印刷、纺织、汽车的标准都不一样）

工业上的"ΔE < 2 就算合格"这类说法，一定要带上前提：哪个 ΔE 公式、什么观察条件、哪个标准。

## 六、小结

- XYZ 是线性的，所以数值差 ≠ 视觉差；MacAdam 椭圆是实测证据
- CIELAB 用立方根做非线性压缩，加上 a\*/b\* 两条色度轴
- Lab 依赖参考白点，离开白点无意义
- Lab 只是"近似"均匀，蓝紫区有已知问题
- 色差有 ΔE76 / ΔE94 / ΔE00 三代，越往后越贴合视觉，也越复杂
- ΔE 是距离，不是合格判据

## 可运行的验证

[`code/color/cielab-delta-e/verify.py`](../../code/color/cielab-delta-e/verify.py) 做三件事：

1. 实现 XYZ→Lab 与反变换，验证往返一致
2. 在 xy 上取等距离的点，转成 Lab 算 ΔE，显示 ΔE 差异很大（xy 不均匀的数值证据）
3. 对若干颜色对同时算 ΔE76 / ΔE94 / ΔE00，显示三者可以有明显出入

```bash
cd code/color/cielab-delta-e
pip install -r requirements.txt
python verify.py
```

## 出处与待核实

**已核实**

- CIELAB 定义与 $f(t)$ 分段、$(6/29)^3$ 阈值：CIE 15:2004 *Colorimetry*, 3rd ed.；原始定义见 CIE 1976 出版物
- L\*、a\*、b\* 的系数 116、500、200：同 CIE 15:2004
- MacAdam 椭圆：D. L. MacAdam, "Visual sensitivities to color differences in daylight", *JOSA* 32(5), 247–274, 1942（实测存在，大小不等）
- ΔE76 定义：CIE 1976
- ΔE94 定义与权重函数：CIE 116-1995, *Industrial colour-difference evaluation*
- ΔE00 定义：CIE 142-2001, *Improvement to industrial colour-difference evaluation*
- D65 / 2° 白点数值（95.047 / 100.000 / 108.883）：常见标准取值，广泛用于 sRGB 相关工作

**待核实**

- 上述白点数值的具体小数位，不同实现（ICC、各软件库）有细微差异，正式对标时应查所依据的标准原文或 ICC 规范。
- "蓝紫区偏差"的具体量化幅度，本文只定性描述；要给出数值需引用 ΔE00 开发过程的研究文献。
- ΔE94 中 $k_L, k_C, k_H$ 的取值惯例（图形艺术常取 1）属行业约定，非标准强制，引用时需说明。

**参考**

- CIE 15:2004, *Colorimetry*, 3rd edition
- CIE 116-1995, *Industrial colour-difference evaluation*
- CIE 142-2001, *Improvement to industrial colour-difference evaluation*
- MacAdam, D. L. "Visual sensitivities to color differences in daylight", *JOSA*, 32(5), 247–274, 1942
- Sharma, G.; Wu, W.; Dalal, E. N. "The CIEDE2000 color-difference formula: Implementation notes, supplementary test data, and mathematical observations", *Color Research & Application*, 30(1), 21–30, 2005（实现细节与测试数据）
- Wyszecki, G.; Stiles, W. S. *Color Science*, 2nd ed., Wiley, 1982
