# ORBIT · 桌面履带机器人外形提案

[返回时间线](../../../docs/timeline.md) · [12 月 22 日](../../../docs/2026-12-22.md) · [12 月 23 日](../../../docs/2026-12-23.md) · [内部布局 v0.2](layout/N3-B-layout-v0.2.pdf)

| 轮次 | 对比图或代表图 | 全部视图 |
|---|---|---|
| 01 · 可拆上身 | [A / B](options.jpg) | [Mochi、Luma 四视图](round-1/) |
| 02 · 角色 | [C–F](round-2/CDEF.jpg) | [芽芽、星仔、柚子、小扳手](round-2/) |
| 03 · 连接与行走 | [G–J](round-3/GHIJ.jpg) | [整机、正面、侧面、拆分](round-3/) |
| 04 · 熊猫与竹节电梯 | [K](round-4/K/K-hero.jpg) · [L / M](round-4/LM-compare.jpg) | [K](round-4/K/) · [L](round-4/L/) · [M](round-4/M/) · [场景对比](round-4/) |
| 05 · 手势 | [N 分镜](round-5/N-storyboard.jpg) | [姿势与动画](round-5/) |
| 06 · 每臂两轴 | [N1–N4](round-6/N1-N4.jpg) | [四种臂型](round-6/) |
| 07 · N3 配色 | [白甲 / 原色 / 银杆](round-7/N3-colors.jpg) | [三色与侧面](round-7/) |
| N3-B · 场景与结构 | [整机](round-7/N3-B-front.jpg) · [竹节电梯](round-7/N3-B-lift.jpg) | [上身拆解](round-7/N3-B-exploded.jpg) · [带标注版](layout/01-exploded.jpg) |
| 屏幕与胸灯 | [四种表情](screen/compare.jpg) | [屏幕动图、底图与磁流体备选](screen/) |
| N3-B 空间预排 | [上身拆解](layout/01-exploded.jpg) | [内部布局 v0.1](layout/N3-B-layout-v0.1.pdf) |
| 08 · 艾克斯 | [举掌叫梯](round-8/cover.jpg) · [竹节电梯](round-8/lift.jpg) | [捧脸](round-8/cheeks.jpg) · [抱竹笋](round-8/shoot.jpg) · [背包](round-8/pack.jpg) · [交互动图](round-8/motions/preview.gif) |
| 08 · 下沉磁吸座 | [整机拆解](round-8/exploded.jpg) | [内部布局 v0.2](layout/N3-B-layout-v0.2.pdf) · [专属头板 A0](../../../hardware/ax-01/AX-H01/) |

[当前装配复核 v0.3](round-8/复核记录.md) · 五种姿态统一下沉座，新增肩部、屏幕、进站检查。拆解图与 v0.2 PDF 为历史资料。

## 第一轮模型说明（仅 A、B Luma，不是 N3-B）

![左为 Mochi，右为 Luma](options.jpg)

沿用[可拆驾驶舱方案](../../../docs/panda-tank-implementation-v1.md)，不替换原概念模型。两款共用底盘与上身接口，图中表情为屏幕内容示意。

| 方案 | 外形（长 × 宽 × 高，mm） | 造型区别 |
|---|---|---|
| A · Mochi（左） | 140 × 110 × 约 169 | 小圆耳、深色手臂、杏橙色饰条 |
| B · Luma（右） | 140 × 110 × 157 | 无顶耳、侧面圆形装饰盖、薄荷色饰条 |

从仓库根目录运行 `python3 mechanical/concept/orbit/model.py`（本机环境：build123d 0.11.1、trimesh、NumPy）。生成 `mechanical/concept/out/orbit/{Mochi,Luma}.{step,glb}`。STEP 用毫米，GLB 用米，`pod` 为可拆上身，`rover` 为底盘。预览图为独立渲染，不随脚本更新。

### 第一轮结构边界

- 头壳前后分件，名义壁厚 1.8 mm。黑色面罩 78 × 50 mm，背后为 48 × 35 mm 暂定屏窗；镜头移到面罩上沿，不再模拟鼻子。2 英寸屏幕的实际可视区、盖板透光区和镜头排线需复核。
- 座舱开口 72 × 52 mm，切一角定位。座舱底面离地 40 mm，舱沿顶面 59 mm；插脚高 16 mm，直边每侧名义间隙 0.35 mm。与原草案相比加高了舱沿。STEP 回读检查了插脚、躯干和手臂与舱口及其下方车体的静态相交情况，未发现体积重叠。
- 仅用 64 × 36 mm 矩形板框、假设 1.6 mm 厚做初步容纳检查。未导入完整带件 PCB、喇叭、电机、电池、磁吸件等。手臂、耳部、装饰件和车体内部仍有造型占位或搭接，扬声器网孔、灯和轮系是外观示意。不是打印或生产装配图。
