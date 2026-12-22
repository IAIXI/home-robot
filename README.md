[![Home Robot · 从语音助手到桌面熊猫机器人的成长时间线](docs/images/panda-timeline.svg)](docs/timeline.md)

**Home Robot · 桌面熊猫机器人**　[项目时间线](docs/timeline.md) · [12 月 22 日图文纪要](docs/2026-12-22.md) · [历代外观图库](mechanical/concept/orbit/) · [内部布局 PDF](mechanical/concept/orbit/layout/N3-B-layout-v0.1.pdf)

| N3-B · 黑肩、黑臂、白腹 | 上身拆解 · 结构预排 |
|:---:|:---:|
| ![三角履带与外露双杆](mechanical/concept/orbit/round-7/N3-B-front.jpg) | ![屏幕、后置喇叭、肩肘及底盘](mechanical/concept/orbit/layout/01-exploded.jpg) |

目标是做一台能对话、在桌面移动、举掌呼叫竹节电梯并回充的机器人。熊猫上身靠磁吸定位，取下后用平底圈独立摆放，接背面 Type-C 供电。

**2026-12-22 · 外观选定 N3-B，内部布局 v0.1 待打样。** 每臂两轴，保留黑底表情和胸灯，暂不加磁流体。下一步先做单臂样架，验证收臂不碰桌、进站不碰翻板，再实测供电峰值。图中动作是演示，不是实机测试。

## 工程入口

- [系统架构 V2.0](docs/robot-system-design-v2.0.md) · [主板分析](hardware/szpi-esp32s3/analysis/) · [履带底盘](hardware/chassis/) · [电梯充电座](hardware/elevator-dock/)
- [控制指令校验与测试](server/) · [N3-B 尺寸与待验证项](docs/2026-12-22.md#layout)
- [从家庭助手到熊猫机器人的完整时间线](docs/timeline.md)收录早期计划、原型、采购模板和旧版图纸。旧文档里的“当前”仅指当时。
