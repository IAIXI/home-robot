# 步骤 0.4：回家后的现场初始化

## 目标

回到家后，先确认 Mac mini 能作为家庭服务器，再识别 ESP32 开发板，最后完成硬件盘点。当天不急着做电机和电池实验。

## 到家后的顺序

### A. 先启动和确认 Mac mini

1. 给 Mac mini 接显示器、键盘和网线（如果方便）；
2. 确认可以正常开机并登录；
3. 打开终端执行：

```bash
system_profiler SPHardwareDataType | grep -E 'Chip|Memory|Serial|Model'
route get default | grep interface
ifconfig | grep 'inet '
```

记录：芯片、内存、当前局域网 IP 和默认网卡。

4. 确认 Mac mini 可以长期通电；
5. 在路由器中为 Mac mini 设置 DHCP 地址保留，避免 IP 改变。

### B. 再识别 ESP32 开发板

开发板只连接 USB，不接电池、电机和驱动板。

先执行：

```bash
ls /dev/cu.* 2>/dev/null
```

连接开发板，等待 5 秒，再执行：

```bash
ls /dev/cu.* 2>/dev/null
system_profiler SPUSBDataType
```

拔出开发板，再执行一次：

```bash
ls /dev/cu.* 2>/dev/null
```

记录新增和消失的串口。

### C. 拍照和盘点

拍摄：

- 开发板正面；
- 开发板背面；
- 芯片、型号和丝印近照；
- USB 接口和排针近照。

按硬件盘点表记录电机、编码器、轮子、底盘、电机驱动、电源、万用表和工具。

### D. 当天不要做

- 不把电机直接接到 ESP32；
- 不给未知型号板子接电池；
- 不直接烧录未知固件；
- 不购买锂电池和无线充电模块；
- 不把 Mac mini 暴露到公网。

## 回传给我

```text
Mac mini 芯片：
Mac mini 内存：
Mac mini 局域网 IP：
默认网卡：
是否可长期通电：

开发板型号/丝印：
连接前串口：
连接后串口：
拔出后串口：
USB 设备信息：

现有电机：
现有编码器：
现有轮子/底盘：
现有驱动：
现有电源：
现有工具：
```

## 当天完成标准

- Mac mini 的局域网 IP 已记录；
- Mac mini 可长期通电的条件已确认；
- ESP32 开发板型号基本确认；
- 已知硬件已盘点；
- 可以据此生成最终第一批采购清单。
