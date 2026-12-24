# 从家庭助手到桌面熊猫机器人

[首页](../README.md) · [12 月 23 日图文纪要](2026-12-23.md) · [12 月 22 日图文纪要](2026-12-22.md) · [历代图库](../mechanical/concept/orbit/) · [提交明细](#commits)

**能找到的最早前身是 2026-10-10 的语音助手方案。机器人作为独立项目，最早有文字和 Git 双重记录的是 2026-11-17。** 日期取自文档正文和 Git 提交；图稿按制图记录排序，时间均为北京时间。下方把原型、决策和实测分开记录。

| 履带当脚 | 可拆驾驶舱 | K · 磁吸平底 | N3-B · 双臂 |
|:---:|:---:|:---:|:---:|
| ![第一版熊猫](images/panda-concept-v1.svg) | ![初版模型](images/panda-tank-render.png) | ![K](../mechanical/concept/orbit/round-4/K/K-hero.jpg) | ![N3-B](../mechanical/concept/orbit/round-7/N3-B-front.jpg) |

<a name="jarvis"></a>

## 2026-10-10 · 先让家庭助手听懂指令

《Jarvis 家庭助手：Mac mini M1 混合方案部署清单》提出：小智终端唤醒，Mac mini 在本地做语音识别，云端负责主要对话与合成，Home Assistant 控制设备，断网时尝试本地模型兜底。后来机器人的语音链路沿用了这个分工。

<details><summary>部署清单摘记 · 保留架构和验收目标</summary>

- 先准备一套 ESP32-S3 语音终端，在主机上配置 Home Assistant，接入允许语音操作的设备，再接小智服务端。
- 本地 SenseVoice 识别；千问或 DeepSeek 主答，Ollama 按需加载；语音合成走云端。将高风险设备排除在语音控制范围外。
- 当时的验收目标：开灯响应在 3 秒内，空调设温和状态查询正确，断网切换后仍可开关设备，重启后服务恢复。
- 这是部署计划，不是验收结果。原清单标明命令未经核对，公开版省略本机配置、网络与凭据示例。
- 上游：[小智终端](https://github.com/78/xiaozhi-esp32) · [小智服务端](https://github.com/xinnan-tech/xiaozhi-esp32-server) · [Home Assistant](https://github.com/home-assistant/core) · [米家集成](https://github.com/XiaoMi/ha_xiaomi_home)

</details>

## 2026-11-17 · 机器人项目建立

16:15 首次提交。目标从语音控制扩展到能移动、避障和回充的实体机器人。先盘点硬件、写控制协议，再做电机实验。当天检查没有识别到目标 USB 设备，只说明当时未确认连接。

[整体计划（11 月 19 日修订为 V1.2）](archive/2026-11/plan-v1.2.md) · [首笔提交](https://github.com/IAIXI/home-robot/commit/85fd0bfbd838f29fa5976f6369154ae2872a37bf) · [原始进度日志](archive/progress-log.md)

<details><summary>展开阶段 0、硬件盘点、固件和交接资料</summary>

- 立项：[验收标准](archive/2026-11/acceptance-criteria.md) · [采购草案](archive/2026-11/bom-v0.1.md) · [采购决策门](archive/2026-11/purchase-decision-gate.md)
- 盘点：[已有物料](archive/2026-11/hardware-inventory.md) · [回传模板](archive/2026-11/hardware-inventory-reply-template.md) · [信息采集说明](archive/2026-11/host-info-script.md) · [脚本](../tools/collect-host-info.zsh)
- 检查：[0.1 物料核对](archive/2026-11/step-0.1-hardware-check.md) → [0.2 USB 识别](archive/2026-11/step-0.2-usb-identification.md) → [0.3 当天结果](archive/2026-11/step-0.3-connection-result.md) → [0.4 现场初始化](archive/2026-11/step-0.4-home-initialization.md) → [0.5 事前准备](archive/2026-11/step-0.5-before-going-home.md)
- 现场：[工作清单](archive/2026-11/home-session-checklist.md) · [执行卡](archive/2026-11/home-execution-card.md) · [交接快照（含后续更新）](archive/2026-11/current-handoff.md)
- 技术：[控制协议](archive/2026-11/robot-control-protocol-v0.1.md) · [固件架构](archive/2026-11/firmware-architecture-v0.1.md) · [电机测试计划](archive/2026-11/phase-1-motor-test-plan.md)

</details>

## 2026-11-19 · 从四面显示回到履带

**14:04–14:18**　V1.1 曾把显示放在移动之前。做过四面反射测试图、桌面虚拟人物和启动器，整理了量屏方法。

**14:24–14:42**　改回实体履带路线，删除虚拟人物原型。这里保留[删除前的原型目录](https://github.com/IAIXI/home-robot/tree/a24964eb394b5e1beb4005ef7200ca009c8fc9f8/display-prototype)，不把它恢复进当前工程。12 月重新引入的是机器人脸上的小屏，不是四面反射方案。

[显示优先 V1.1](archive/2026-11/display-first-roadmap-v1.1.md) · [结构决策表](archive/2026-11/d0-display-decision-sheet.md) · [量屏卡](archive/2026-11/d0-1-screen-measurement-card.md) · [履带路线 V1.2](archive/2026-11/tracked-robot-roadmap-v1.2.md)

**14:46–15:30**　T0 暂定现成双履带、实验重量 1–3 kg、外部低压供电，先不装屏幕和电池。补齐选型、询价和到货检查。实现[动作指令校验](../server/)，6 项单元测试通过；没有驱动实物。见[当次验收](archive/2026-11/current-acceptance.md)。

<details><summary>展开 T0 选型、采购协作和 T1 到货资料</summary>

- 入门：[硬件指南](archive/2026-11/hardware-beginner-guide.md) · [尺寸卡](archive/2026-11/t0-tracked-sizing-card.md) · [默认方案](archive/2026-11/t0-default-profile-proposal.md) · [当时待办](archive/2026-11/t0-next-action.md)
- 选型：[底盘指南](archive/2026-11/t0-tracked-chassis-selection-guide.md) · [候选审核](archive/2026-11/t0-chassis-candidate-review.md) · [评分规则](archive/2026-11/t0-chassis-scoring-rubric.md) · [审核结果](archive/2026-11/t0-review-result-template.md)
- 采购：[协作流程](archive/2026-11/t0-purchase-collaboration-flow.md) · [采购表](archive/2026-11/t0-tracked-bom-template.md) · [卖家问询](archive/2026-11/t0-seller-parameter-request.md) · [参数采集](archive/2026-11/t0-candidate-data-capture.md) · [T1 到货检查](archive/2026-11/t1-tracked-arrival-safety-check.md)

</details>

## 2026-12-21 至 22 日上午 · 桌面机器人与电梯合并设计

12 月 21 日的 [V2.0 系统方案](robot-system-design-v2.0.md) 在次日入库。[D01–D17 决策记录](design-decisions-2026-12.md)保留了被替代的单芯片、双串电池、无线充电和初版熊猫造型。

- **语音与硬件**：自制小智终端。为保留摄像头与 IPS 屏，把运动和防跌落交给底盘控制器，电梯另设控制器。[主板工程与引脚分析](../hardware/szpi-esp32s3/analysis/) · [来源声明](../hardware/szpi-esp32s3/NOTICE.md) · [系统连接图](images/robot-system-links.svg)
- **桌面优先**：放弃重型地面路线，改用 N20、单节 18650 和四角防跌落。[底盘方案](../hardware/chassis/) · [早期侧视图](images/robot-side-view.svg)
- **电梯兼充电座**：用 ESP-NOW 表明意图，朝向只做核对。双侧翻板、对称触点，允许双向进出。[电梯方案](../hardware/elevator-dock/) · [正视图](images/elevator-front-view.svg) · [平台触点](images/elevator-platform-contacts.svg)
- **12 月 22 日 10:01–10:44**：系统方案、决策和示意图先后入库。比较[五种外观](images/robot-style-options.svg)后选择可拆熊猫驾驶舱。为减小过坡刮底风险，翻板改 80 mm、离地间隙改 8 mm、顶针伸出改 10 mm。留下 [V1 实施草案](panda-tank-implementation-v1.md)、[侧视](images/panda-tank-side.svg)、[俯视](images/panda-tank-top.svg)和[首版模型脚本](../mechanical/concept/panda_tank_concept.py)。

## 2026-12-22 · 从概念模型到 N3-B

| 时间 | 为什么改 | 这一轮留下什么 |
|---|---|---|
| 11:46–11:49 | 不必照着真熊猫捏外形 | [A / B 可拆模型](../mechanical/concept/orbit/options.jpg) |
| 13:54–14:53 | 先比角色，不急着精建模 | [C–F 四个角色](../mechanical/concept/orbit/round-2/CDEF.jpg) |
| 15:42 | 比较行走和连接方式 | [G–J 四套结构](../mechanical/concept/orbit/round-3/GHIJ.jpg) |
| 16:14–16:22 | 要三角履带、磁吸平底、竹节电梯，减少圆润感 | [K](../mechanical/concept/orbit/round-4/K/) → [L / M](../mechanical/concept/orbit/round-4/LM-compare.jpg) |
| 17:27 | 手势要有用途 | [N 举掌叫梯分镜](../mechanical/concept/orbit/round-5/N-storyboard.jpg) |
| 17:52–17:59 | 控制关节数，保留机械感和熊猫配色 | [每臂两轴](../mechanical/concept/orbit/round-6/N1-N4.jpg) → [N3-B 外露双杆](../mechanical/concept/orbit/round-7/N3-colors.jpg) |
| 18:03–18:14 | 表情和标签留在屏幕，胸腔优先留给机构 | [屏幕与磁流体试案](../mechanical/concept/orbit/screen/) |
| 18:27 | 先看能否放下，再决定怎么打样 | [四页内部布局 v0.1](../mechanical/concept/orbit/layout/N3-B-layout-v0.1.pdf) |

[阅读当天图文纪要和待验证项 →](2026-12-22.md)　·　[早期图纸索引](images/)　·　[ORBIT 全部视图](../mechanical/concept/orbit/)

## 2026-12-23 · 从艾克斯的捧脸动作到头板原理图

[![艾克斯 B 版：举掌叫梯、喂竹笋、装背包](../mechanical/concept/orbit/round-8/motions/preview.gif)](2026-12-23.md)

| 阶段 | 设计取舍 | 图稿与可复现资源 |
|---|---|---|
| 面罩 | 八边形外壳里放矩形整屏；保留耳朵，镜头移到面罩内上沿 | [屏幕与头部演变](../mechanical/concept/orbit/round-8/archive/display/) |
| 标志 | 比较切角、熊猫、竹叶与具象徽记后，选用有两处眼斑镂空的**熊猫 X** | [原始矢量](../mechanical/concept/orbit/round-8/archive/x-v1/B-Panda-light.svg) |
| 机械臂 | 每臂两轴 → 每侧一舵机四杆 → A 侧摆、B 捧脸、C 屈肘。选 B，掌间给竹笋留空 | [三份离线演示](../mechanical/concept/orbit/round-8/motions/) · [净距复核](../mechanical/concept/orbit/round-8/clearance.py) |
| 磁互动 | 叫梯感应点从竹柱移到脸侧，胸前吸附竹笋，后盖装无源背包 | [四张外观图与设计记录](2026-12-23.md) · [外观生成脚本](../mechanical/concept/orbit/round-8/render.py) |
| 配色 | 从黑肩白腹、黑底盘改为黑身、白底盘，头部和黑色三角履带不变，竹绿只作点缀 | [定稿配色](../mechanical/concept/orbit/round-8/idle.jpg) |
| 内部布局 | 座圈和上身下沉 6.6 mm，模型高度约 164.9 mm；发现参考屏体四角顶壳 | [布局 v0.2](../mechanical/concept/orbit/layout/N3-B-layout-v0.2.pdf) · [整机拆解与乘梯](2026-12-23.md#layout) |
| 专属 PCB | 面包板留作验证，选模组直焊；分头板、胸板和底盘，舵机电流不经过头板 | [AX-01 分板](../hardware/ax-01/) · [引脚分配](../hardware/ax-01/head-pins.csv) |
| 头板 A0 | 完成芯片初选和五页原理图，核对工程格式与引脚网络 | [A0 工程与清单](https://github.com/IAIXI/home-robot/tree/f04080c756377efcee67b9d670d1132b50e30b9b/hardware/ax-01/AX-H01) |

## 2026-12-24 · 头板 A1 与胸板 A0

[六页原理图](../hardware/ax-01/AX-H01/AX-H01.html)加入舵机心跳超时保护、2 A 降压和相机电平转换，改用 PAM8302A。导入副本后原理图 DRC 无错误、无警告。[EDA 工程](../hardware/ax-01/AX-H01/AX-H01.epro2) · [装配边界与验证](../hardware/ax-01/AX-H01/) · [BOM](../hardware/ax-01/AX-H01/BOM.csv)

同日两处缺货料换为立创有货的等效料：U12 改为 SN74LVC1G123DCUR（DCU 封装），C80/C83 改为 CGA0805C0G103J500MT。

**胸板 AX-T01 A0。** [五页原理图](../hardware/ax-01/AX-T01/AX-T01.html)：TPS2121 在底盘 5 V 与背部 USB-C 间选源（底盘优先），TPS63070 单独稳压头板 5 V；舵机支路默认断开、限流，`SERVO_EN` 本地下拉；PWM、UART 与 `STOP_N` 加掉电隔离；TCA9534 驱动五颗绿灯并读三路检测。J1 与头板 J8 的 14 针逐针一致，两个工程导入副本后原理图 DRC 均无错误、无警告。[EDA 工程](../hardware/ax-01/AX-T01/AX-T01.epro2) · [说明与待测项](../hardware/ax-01/AX-T01/) · [BOM](../hardware/ax-01/AX-T01/BOM.csv)

参考屏 ET032QV02-T 经核为 TN 常白屏，不再采用。国内常见的 3.2 英寸 IPS 外框为 55.04 × 77.70 mm，放不进 94 × 68 mm 头壳；改按 50.0 × 69.2 mm 的 2.8 英寸 IPS 评估，先买带板模块验证黑底和背光。

下一步：屏幕到货后核实外框、排线与背光，再做头板和胸板 PCB 布局；底盘须保证 5 V 不早于本地 3.3 V 有效、掉电时 I/O 高阻。尚未打样，磁互动和电梯联动仍是设计方案。

<a name="commits"></a>

## Git 提交明细

<details><summary>展开本次整理前的 33 笔提交（2026-11-17 至 2026-12-22 10:44）</summary>

| 日期和时间 | 提交 | 内容 |
|---|---|---|
| 2026-11-17 16:15:11 | [`85fd0bf`](https://github.com/IAIXI/home-robot/commit/85fd0bfbd838f29fa5976f6369154ae2872a37bf) | 建立项目、硬件盘点、控制协议和固件草案 |
| 2026-11-17 16:16:19 | [`7284c55`](https://github.com/IAIXI/home-robot/commit/7284c55dac443be2815558a25f14c729a6cea445) | 记录初始化进度 |
| 2026-11-17 16:19:32 | [`17f316c`](https://github.com/IAIXI/home-robot/commit/17f316caca10033cbfd934286268df1b060f6872) | 补充现场执行卡 |
| 2026-11-17 16:21:59 | [`00cd3f4`](https://github.com/IAIXI/home-robot/commit/00cd3f4df3c03924987c4d2b22faab4e8592a739) | 整理项目交接状态 |
| 2026-11-19 14:04:14 | [`42a8ff5`](https://github.com/IAIXI/home-robot/commit/42a8ff53dd791689059f409489166634f5fd3db4) | 切换到显示优先路线 |
| 2026-11-19 14:07:19 | [`ea803ea`](https://github.com/IAIXI/home-robot/commit/ea803ea4fb56fadf191acf18110616be179e891e) | 整理显示结构决策表 |
| 2026-11-19 14:10:34 | [`dea9140`](https://github.com/IAIXI/home-robot/commit/dea9140d1a48aa8e6b97e0757878c4fb13d7b727) | 增加四面反射测试图 |
| 2026-11-19 14:13:59 | [`0cb21b4`](https://github.com/IAIXI/home-robot/commit/0cb21b447e696e97f58cd6e612d4d1be4af7ddb8) | 制作桌面人物交互原型 |
| 2026-11-19 14:16:15 | [`e441b24`](https://github.com/IAIXI/home-robot/commit/e441b246883b5020a635eab9fad53225a57a0546) | 加入桌面原型启动器 |
| 2026-11-19 14:18:06 | [`a24964e`](https://github.com/IAIXI/home-robot/commit/a24964eb394b5e1beb4005ef7200ca009c8fc9f8) | 加入量屏卡 |
| 2026-11-19 14:24:51 | [`2622194`](https://github.com/IAIXI/home-robot/commit/26221942461814cbacfa1207ca5cb7f28ca9541a) | 恢复履带主路线 |
| 2026-11-19 14:42:38 | [`3417ae8`](https://github.com/IAIXI/home-robot/commit/3417ae8dd02bc8684bc97de71d5ef0cbe7bbd5af) | 移除虚拟人物原型 |
| 2026-11-19 14:46:41 | [`a3b8c74`](https://github.com/IAIXI/home-robot/commit/a3b8c74743556273daabe0f513163aaeb8d5600f) | 增加履带底盘选型指南 |
| 2026-11-19 14:49:09 | [`f76662e`](https://github.com/IAIXI/home-robot/commit/f76662e8f8e3268dcbdcf60128294e14ec48949f) | 增加履带采购模板 |
| 2026-11-19 14:58:15 | [`c1258eb`](https://github.com/IAIXI/home-robot/commit/c1258ebb856106ee22d11df7bfd6da2338cdc3e0) | 将计划对齐履带方案 |
| 2026-11-19 14:58:55 | [`826d2ab`](https://github.com/IAIXI/home-robot/commit/826d2ab9b5f4d0e382ae14de144cadc9e6753d4b) | 记录路线调整 |
| 2026-11-19 15:00:46 | [`936b624`](https://github.com/IAIXI/home-robot/commit/936b62418cce5f436b694c5b34640c565a12c0a4) | 提出 T0 默认方案 |
| 2026-11-19 15:09:58 | [`8244091`](https://github.com/IAIXI/home-robot/commit/8244091503c884268b7aa4efe4266841b014f9fa) | 确认 T0 默认方案 |
| 2026-11-19 15:12:17 | [`36ec937`](https://github.com/IAIXI/home-robot/commit/36ec9378fe82171407794c35e489fc8762a53df4) | 建立底盘候选审核表 |
| 2026-11-19 15:14:04 | [`884e479`](https://github.com/IAIXI/home-robot/commit/884e479ba68444c2156b143e7878a109a3c53cd3) | 整理卖家询问模板 |
| 2026-11-19 15:15:33 | [`2264764`](https://github.com/IAIXI/home-robot/commit/2264764bec643a1c5e8ca5f03d725a06c8220b5e) | 制定选型评分规则 |
| 2026-11-19 15:17:06 | [`d9a468c`](https://github.com/IAIXI/home-robot/commit/d9a468c3bc8997950540da2f622c972d33fc32a7) | 增加采购协作流程 |
| 2026-11-19 15:18:58 | [`b833bf3`](https://github.com/IAIXI/home-robot/commit/b833bf31bf6700950127e019f8da9b0974469b04) | 加入到货安全检查 |
| 2026-11-19 15:22:10 | [`95d1de8`](https://github.com/IAIXI/home-robot/commit/95d1de892ee8532ef5979f923d0c19e014dcc2f2) | 实现动作指令校验和单元测试 |
| 2026-11-19 15:24:24 | [`f694c1a`](https://github.com/IAIXI/home-robot/commit/f694c1af00d3f5dfdad9281005d9e00572863b47) | 增加候选参数采集表 |
| 2026-11-19 15:26:07 | [`88e9a89`](https://github.com/IAIXI/home-robot/commit/88e9a891178aeabe9fb6dfb2eef60e80e5f9cd5d) | 增加审核结果模板 |
| 2026-11-19 15:27:21 | [`ec39f50`](https://github.com/IAIXI/home-robot/commit/ec39f50afc144b18af212ff4e3ae7e8337f2de20) | 定义 T0 下一步 |
| 2026-11-19 15:30:48 | [`ad498b0`](https://github.com/IAIXI/home-robot/commit/ad498b0de18e1f1fc08e1e3702e6879f2d5172eb) | 记录当次验收结果 |
| 2026-12-22 10:01:51 | [`ba07343`](https://github.com/IAIXI/home-robot/commit/ba073438e40fa427a88bed8b61678e872977e051) | 提交桌面机器人方案、主板分析、底盘和电梯设计 |
| 2026-12-22 10:07:56 | [`0811f33`](https://github.com/IAIXI/home-robot/commit/0811f332eb25f0eeac7bcb04673a7063f9f98294) | 记录 12 月决策和进度 |
| 2026-12-22 10:11:05 | [`63ecc0d`](https://github.com/IAIXI/home-robot/commit/63ecc0d20160e629bae8af43260ee07aa029b4cd) | 归档 SVG 示意图并嵌入文档 |
| 2026-12-22 10:38:17 | [`d29ae64`](https://github.com/IAIXI/home-robot/commit/d29ae64ae3805b3aef7f92cb74d5125e1fb51d6e) | 提交驾驶舱布局并加长电梯翻板 |
| 2026-12-22 10:44:41 | [`c9cd2df`](https://github.com/IAIXI/home-robot/commit/c9cd2dfe8098e83e042d3c27a3528d6eb7ce62fa) | 加入初版 3D 概念模型和渲染图 |

</details>

[查看本次整理及之后的提交](https://github.com/IAIXI/home-robot/commits/main/)
