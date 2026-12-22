# ESP32 固件架构 V0.1

> 这是硬件型号确认后的实现蓝图。当前不绑定具体 GPIO。

## 模块划分

```text
firmware/
├── app/              # 启动、主循环、系统状态
├── board/            # 板卡和 GPIO 配置
├── motor/            # PWM、方向和驱动使能
├── encoder/          # A/B 相计数和速度计算
├── motion/           # 差速运动、距离和角度控制
├── protocol/         # USB 串口/Wi-Fi 命令解析
├── safety/           # 急停、看门狗、超时和故障
└── sensors/          # 后续加入电量、避障、红外
```

## 分层原则

### Board 层

只保存板卡相关信息：

- GPIO 编号；
- PWM 通道；
- 定时器；
- 编码器中断；
- 供电和板卡能力。

换开发板时，尽量只修改这一层。

### Motor 层

提供统一接口：

```cpp
void leftMotorSet(int direction, uint8_t pwm);
void rightMotorSet(int direction, uint8_t pwm);
void motorStop();
```

其中：

```text
direction = -1：反转
 direction = 0：停止
 direction = 1：正转
pwm = 0～255
```

### Encoder 层

提供：

```cpp
int32_t leftTicks();
int32_t rightTicks();
float leftRpm();
float rightRpm();
void resetTicks();
```

### Motion 层

负责把目标动作转为左右轮动作：

```cpp
moveForward(distanceCm, speedPct)
moveBackward(distanceCm, speedPct)
turnLeft(angleDeg, speedPct)
turnRight(angleDeg, speedPct)
stopMotion()
```

### Protocol 层

阶段 1：解析 USB 串口命令；

```text
F distance speed
B distance speed
L angle speed
R angle speed
S
P
```

阶段 6：增加 JSON/Wi-Fi/MCP 适配，但不修改 Motor、Encoder 和 Motion 的核心接口。

### Safety 层

任何一个条件触发都执行 `motorStop()`：

- 急停；
- 命令超时；
- 心跳超时；
- 看门狗复位前的安全停机；
- 电量过低；
- 传感器报告障碍；
- 参数超出限制；
- 驱动或电源故障。

## 主循环伪代码

```cpp
void loop() {
    protocolPoll();
    encoderUpdate();
    safetyUpdate();

    if (safetyFault()) {
        motorStop();
        motionAbort();
        reportFault();
        return;
    }

    motionUpdate();
    reportPeriodicState();
}
```

## 第一版不实现

- SLAM；
- 摄像头识别；
- 自主路径规划；
- 电池充电控制；
- 红外回充；
- 语音识别。

这些属于后续阶段，不能阻塞电机实验台。
