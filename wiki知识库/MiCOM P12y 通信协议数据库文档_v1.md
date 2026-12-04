# MiCOM P12y 通信协议数据库文档

版本：v1 · 更新时间：2026-11-16 15:50

# MiCOM P12y 通信协议数据库文档

## 1. 引言

本文档描述了 MiCOM P127、P126 和 P125 继电器（本文档中统称为 P12y）的不同通信协议特性。继电器上可用的通信协议包括：

- [[MODBUS]]
- [[IEC 60870-5-103]]
- K-BUS/COURIER（不可用）
- [[DNP3]]

### 1.1 术语表

| 术语 | 定义 |
|------|------|
| le | 接地故障电流测量值 |
| Ue | 通过后面板输入端子直接测量的残余电压 |
| Pe | 接地故障功率（计算值） |
| leCosPhi | 接地故障电流有功分量 |
| MWh+ | 正有功电能 |
| MWh- | 负有功电能 |
| MVARh+ | 正无功电能 |
| MVARh- | 负无功电能 |
| MVAh | 视在电能 |
| pf | 16位字的低字节 |
| PF | 16位字的高字节 |
| Dec | 十进制表示值 |
| Hex | 十六进制表示值 |

## 2. MODBUS 协议

MiCOM P12y 继电器可通过 RS 485 链路进行通信。接线端子位于后面板（端子 31 和 32）。应用的 ModBus 协议符合 [[MODBUS RTU]] 标准。

### 2.1 MODBUS 连接技术特性

#### 2.1.1 MODBUS 连接参数

MODBUS 连接的不同参数如下：

- 隔离型两点式 RS485 连接（2kV 50Hz）
- MODBUS 线路协议采用 RTU 模式

**通信速率**（可通过继电器前面板操作员对话框配置）：

| 波特率（十进制） |
|------------------|
| 300 |
| 600 |
| 1200 |
| 2400 |
| 4800 |
| 9600 |
| 19200 |
| 38400 |

**字符传输模式**（通过操作员对话框配置）：

| 模式 |
|------|
| 1 起始位 / 8 数据位 / 1 停止位：共 10 位 |
| 1 起始位 / 8 数据位 / 偶校验 / 1 停止位：共 11 位 |
| 1 起始位 / 8 数据位 / 奇校验 / 1 停止位：共 11 位 |
| 1 起始位 / 8 数据位 / 2 停止位：共 11 位 |

#### 2.1.2 交换消息同步

在线上接收到超过或等于 3 字节传输时间的静默后，任何接收到的字符均被视为帧起始。

#### 2.1.3 消息有效性校验

帧的验证通过 16 位循环冗余校验（[[CRC]]）执行。生成多项式为：

$$1 + x^2 + x^{15} + x^{16} = 1010000000000001 \text{ binary} = A001h$$

#### 2.1.4 地址

为将保护设备集成到控制和监控系统中，必须通过本地控制面板设置地址。地址可选择范围为 1 至 255。地址 0 保留用于广播消息。

### 2.2 保护设备可用的 MODBUS 功能

保护设备数据可通过功能码进行读取或修改。以下是可用的功能码：

| 功能号 | 数据读取 | 数据写入 | 数据格式与类型 |
|--------|----------|----------|----------------|
| 1 | X | | N 位 |
| 2 | X | | N 位 |
| 3 | X | | N 字 |
| 4 | X | | N 字 |
| 5 | | X | 1 位 |
| 6 | | X | 1 字 |
| 7 | 快速 | | 8 位 |
| 8 | X | | 诊断计数器 |
| 11 | X | | 事件计数器 |
| 15 | | X | N 位 |
| 16 | | X | N 字 |

### 2.3 ModBus 协议描述

[[MODBUS]] 是一种主从协议，每次交换涉及主设备请求数据和从设备响应数据。

#### 2.3.1 从保护设备（从站）接收的帧大小

**主站发送的帧（查询）：**

| 从站编号 | 功能码 | 信息 | CRC16 |
|----------|--------|------|-------|
| 1 字节 | 1 字节 | n 字节 | 2 字节 |
| 0 至 FFh | 1 至 10h | | |

**从站地址：**
从站地址范围为 1 至 255。从站地址等于 0 的传输帧是全局寻址到所有已安装设备（广播帧）。

**功能码：**
已处理的 MODBUS 功能（1 至 16）。

**数据：**
包含对主站查询的回复数据。

**CRC16：**
由从站计算的 CRC16 值。

**功能码（异常响应）：**
从站在异常响应帧中返回的功能码是其最高有效位（位 7）被强制为 1 的码。

**错误码：**
在 MODBUS 协议的 8 个异常码中，保护设备管理其中两个：

- **码 01**：功能码未授权或未知
- **码 03**：数据字段中的值未授权（错误代码）

**CRC16：**
从站计算 CRC16 值。
> 注意：从站设备不响应主站发送的全局广播帧。

#### 2.3.2 从继电器发送的帧格式

**发送的帧（响应）：**

| 从站编号 | 功能码 | 数据 | CRC16 |
|----------|--------|------|-------|
| 1 字节 | 1 字节 | n 字节 | 2 字节 |
| 1 至 FFh | 1 至 10h | | |

#### 2.3.3 消息有效性校验

当 MiCOM P12y 继电器（从站）接收到主站查询时，它验证该帧：

- 如果 [[CRC]] 不正确，该帧被丢弃为无效。从站不回复数据请求。主站必须重新发送其数据请求。除广播消息外，这是从站不回复主站数据请求的唯一情况。
- 如果 CRC 正确但从站无法处理数据请求，则向主站发送异常响应。

**警告帧（响应）：**

| 从站编号 | 功能码 | 错误码 | CRC16 |
|----------|--------|--------|-------|
| 1 字节 | 1 字节 | 1 字节 | 2 字节 |
| 1 至 FFh | 81h 或 83h 或 8Ah 或 8Bh | | pf ... PF |

**从站编号：**
从站设备的地址范围在 1 到 255 之间。

**警告码：**
在 MODBUS 协议的 8 个警告码中，继电器管理其中两个：

- **码 01**：功能码未授权或未知
- **码 03**：数据字段中的值未授权（错误数据）

## 3. 数据库组织

应用映射按页面组织。特性如下：

| 页面 | 数据类型 | 读取权限 | 写入权限 | 功能号 |
|------|----------|----------|----------|--------|
| 0h | 产品信息、远程信号、测量（第1部分） | X | | 3, 4 和 5 |
| 1h | 通用远程参数（第1部分） | X | X | 1, 2, 3, 4, 5, 6, 15 和 16 |
| 2h (24h) | 设置组1远程参数 | X | X | 3, 4, 6 和 16 |
| 3h (26h) | 设置组2远程参数 | X | X | 3, 4, 6 和 16 |
| 4h | 远程控制 | X | X | 1, 2, 3, 4, 5, 6, 15 和 16 |
| 5h | 布尔方程参数 | X | X | 3, 4, 6 和 16 |
| 6h | 通用远程参数（第2部分） | X | X | 1, 2, 3, 4, 5, 6, 15 和 16 |
| 7h | 设备状态 | 快速 | | 3, 4 和 5 |
| 8h | 时间同步 | X | X | 3, 4 和 16 |
| 9h – 22h | 扰动记录 | X | | 3 和 4 |
| 23h | 测量（第2部分） | X | | 3, 4 和 5 |
| 28h | 设置组3远程参数 | X | X | 3, 4, 6 和 16 |
| 2Ah | 设置组4远程参数 | X | X | 3, 4, 6 和 16 |
| 2Ch | 设置组5远程参数 | X | X | 3, 4, 6 和 16 |
| 2Eh | 设置组6远程参数 | X | X | 3, 4, 6 和 16 |
| 30h | 设置组7远程参数 | X | X | 3, 4, 6 和 16 |
| 32h | 设置组8远程参数 | X | X | 3, 4, 6 和 16 |
| 35h – 36h | 事件记录 | X | | 3 和 4 |
| 37h | 故障记录 | X | | 3 和 4 |
| 38h – 3Dh | 扰动选择 | X | | 3 和 4 |
| 3Eh | 故障记录 | X | | 3 和 4 |
| 5Ah | 错误计数器 | X | | 3 和 4 |

### 3.1 产品信息、远程信号、测量

#### 3.1.1 页面 0H - 产品信息、远程信号、测量（第1部分）

[[[COMPLEX_TABLE_X]]]

#### 3.1.2 页面 23H – 测量 / P127 带测量 CT（第2部分）

[[[COMPLEX_TABLE_X]]]

### 3.2 通用远程参数

#### 3.2.1 页面 1H - 通用远程参数（第1部分）

[[[COMPLEX_TABLE_X]]]

#### 3.2.2 页面 6H - 通用远程参数（第2部分）

[[[COMPLEX_TABLE_X]]]

### 3.3 保护组参数

#### 3.3.1 页面 2H - 设置组1远程参数

[[[COMPLEX_TABLE_X]]]

#### 3.3.2 页面 25H - 设置组1远程参数

[[[COMPLEX_TABLE_X]]]

#### 3.3.3 页面 3H - 设置组2远程参数

[[[COMPLEX_TABLE_X]]]

#### 3.3.4 页面 24H: 设置组1远程参数

[[[COMPLEX_TABLE_X]]]

#### 3.3.5 页面 26H - 设置组2远程参数

[[[COMPLEX_TABLE_X]]]

#### 3.3.6 页面 28H - 设置组3远程参数

[[[COMPLEX_TABLE_X]]]

#### 3.3.7 页面 2AH - 设置组4远程参数

[[[COMPLEX_TABLE_X]]]

#### 3.3.8 页面 2CH - 设置组5远程参数

[[[COMPLEX_TABLE_X]]]

#### 3.3.9 页面 2EH - 设置组6远程参数

[[[COMPLEX_TABLE_X]]]

#### 3.3.10 页面 30H - 设置组7远程参数

[[[COMPLEX_TABLE_X]]]

#### 3.3.11 页面 32H - 设置组8远程参数

[[[COMPLEX_TABLE_X]]]

### 3.4 布尔方程

#### 3.4.1 页面 5H - 布尔方程参数

[[[COMPLEX_TABLE_X]]]

### 3.5 远程控制、设备状态与时间同步

#### 3.5.1 页面 4H - 远程控制

[[[COMPLEX_TABLE_X]]]

#### 3.5.2 页面 7H - 设备状态

[[[COMPLEX_TABLE_X]]]

#### 3.5.3 页面 8H - 时间同步

[[[COMPLEX_TABLE_X]]]

### 3.6 扰动记录

#### 3.6.1 页面 9H 至 21H - 扰动记录数据

[[[COMPLEX_TABLE_X]]]

#### 3.6.2 页面 22H - 扰动记录索引帧

[[[COMPLEX_TABLE_X]]]

#### 3.6.3 页面 38H 至 3CH - 扰动记录与通道选择

[[[COMPLEX_TABLE_X]]]

#### 3.6.4 页面 3DH - 可用扰动记录数量

[[[COMPLEX_TABLE_X]]]

### 3.7 事件记录

#### 3.7.1 页面 35H - 事件记录数据

[[[COMPLEX_TABLE_X]]]

#### 3.7.2 页面 36H - 最早事件数据

[[[COMPLEX_TABLE_X]]]

### 3.8 故障记录

#### 3.8.1 页面 37H - 故障记录

[[[COMPLEX_TABLE_X]]]

#### 3.8.2 页面 3EH - 最早故障记录

[[[COMPLEX_TABLE_X]]]

### 3.9 错误计数器

#### 3.9.1 页面 5AH - 错误计数器

[[[COMPLEX_TABLE_X]]]

## 4. 映射格式描述

### 4.1 扰动记录附加信息

#### 4.1.1 用于扰动记录的 MODBUS 请求定义

[[[COMPLEX_TABLE_X]]]

#### 4.1.2 查询扰动记录数量的请求

[[[COMPLEX_TABLE_X]]]

#### 4.1.3 服务请求

[[[COMPLEX_TABLE_X]]]

#### 4.1.4 扰动记录上传请求

[[[COMPLEX_TABLE_X]]]

#### 4.1.5 索引帧上传请求

[[[COMPLEX_TABLE_X]]]

#### 4.1.6 检索最早未确认事件的请求

[[[COMPLEX_TABLE_X]]]

#### 4.1.7 检索特定事件的请求

[[[COMPLEX_TABLE_X]]]

#### 4.1.8 用于检索故障记录的 Modbus 请求定义

[[[COMPLEX_TABLE_X]]]

# 3.1 Product information, remote signalling, measurements

## 3.1.1 Page 0H - Product information, remote signalling, measurements (part 1)

### 电流测量参数（Phase A - IA）

| 地址（十六进制） | 数据项 | 数据类型 | 字节数 | 说明 | 格式 | 适用型号 |
|----------------|--------|----------|--------|------|------|----------|
| 2342 | THD | 10000 | 1 | 0.01% | F1 | P127 |
| 2343 | Harmonic 2 | 10000 | 1 | 0.01% | F1 | P127 |
| 2344 | Harmonic 3 | 10000 | 1 | 0.01% | F1 | P127 |
| 2345 | Harmonic 4 | 10000 | 1 | 0.01% | F1 | P127 |
| 2346 | Harmonic 5 | 10000 | 1 | 0.01% | F1 | P127 |
| 2347 | Harmonic 6 | 10000 | 1 | 0.01% | F1 | P127 |
| 2348 | Harmonic 7 | 10000 | 1 | 0.01% | F1 | P127 |
| 2349 | Harmonic 8 | 10000 | 1 | 0.01% | F1 | P127 |
| 234A | Harmonic 9 | 10000 | 1 | 0.01% | F1 | P127 |
| 234B | Harmonic 10 | 10000 | 1 | 0.01% | F1 | P127 |
| 234C-2359 | Reserve | - | - | - | - | - |
| 235A | TDD | 0-65534 | 1 | 0.01% | F1 | P127 |
| 235B | Angle Icm^lam | 0-65534 | 1 | 360°/65536 | F1 | P127 |
| 235C-235D | RMS | Float 32bits | - | A | F88 | P127 |
| 235E | Reserved | - | - | - | - | - |
| 235F | K factor | 0-65534 | 1 | 0.01% | F1 | P127 |

### 电压测量参数（VA 或 UAB）

| 地址（十六进制） | 数据项 | 数据类型 | 字节数 | 说明 | 格式 | 适用型号 |
|----------------|--------|----------|--------|------|------|----------|
| 2360-2361 | Fondamental | Float 32bits | - | V | F88 | P127 |
| 2362 | THD | 10000 | 1 | 0.01% | F1 | P127 |
| 2363 | Harmonic 2 | 10000 | 1 | 0.01% | F1 | P127 |
| 2364 | Harmonic 3 | 10000 | 1 | 0.01% | F1 | P127 |
| 2365 | Harmonic 4 | 10000 | 1 | 0.01% | F1 | P127 |
| 2366 | Harmonic 5 | 10000 | 1 | 0.01% | F1 | P127 |
| 2367 | Harmonic 6 | 10000 | 1 | 0.01% | F1 | P127 |
| 2368 | Harmonic 7 | 10000 | 1 | 0.01% | F1 | P127 |
| 2369 | Harmonic 8 | 10000 | 1 | 0.01% | F1 | P127 |
| 236A | Harmonic 9 | 10000 | 1 | 0.01% | F1 | P127 |
| 236B | Harmonic 10 | 10000 | 1 | 0.01% | F1 | P127 |
| 236C-2379 | Reserve | - | - | - | - | - |
| 237A | Angle Va^Ia or Uab^Ic | 0-65534 | 1 | 360°/65536 | F1 | P127 |
| 237B | Angle Va^Iam or Uab^Iam | 0-65534 | 1 | 360°/65536 | F1 | P127 |
| 237C-237D | RMS | Float 32bits | - | V | F88 | P127 |
| 237E | Reserved | - | - | - | - | - |
| 237F | K factor | 0-65534 | 1 | 0.01% | F1 | P127 |

### 电压测量参数（VB 或 UBC）

| 地址（十六进制） | 数据项 | 数据类型 | 字节数 | 说明 | 格式 | 适用型号 |
|----------------|--------|----------|--------|------|------|----------|
| 2380-2381 | Fondamental | Float 32bits | - | V | F88 | P127 |
| 2382 | THD | 10000 | 1 | 0.01% | F1 | P127 |
| 2383 | Harmonic 2 | 10000 | 1 | 0.01% | F1 | P127 |
| 2384 | Harmonic 3 | 10000 | 1 | 0.01% | F1 | P127 |
| 2385 | Harmonic 4 | 10000 | 1 | 0.01% | F1 | P127 |
| 2386 | Harmonic 5 | 10000 | 1 | 0.01% | F1 | P127 |
| 2387 | Harmonic 6 | 10000 | 1 | 0.01% | F1 | P127 |
| 2388 | Harmonic 7 | 10000 | 1 | 0.01% | F1 | P127 |
| 2389 | Harmonic 8 | 10000 | 1 | 0.01% | F1 | P127 |
| 238A | Harmonic 9 | 10000 | 1 | 0.01% | F1 | P127 |
| 238B | Harmonic 10 | 10000 | 1 | 0.01% | F1 | P127 |
| 238C-2399 | Reserve | - | - | - | - | - |
| 239A | Angle Vb^Ib or Ubc^Ia | 0-65534 | 1 | 360°/65536 | F1 | P127 |
| 239B | Angle Vb^Iam or Ubc^Iam | 0-65534 | 1 | 360°/65536 | F1 | P127 |
| 239C-239D | RMS | Float 32bits | - | V | F88 | P127 |
| 239E | Reserved | - | - | - | - | - |
| 239F | K factor | 0-65534 | 1 | 0.01% | F1 | P127 |

### 电压测量参数（VC 或 UCA）

| 地址（十六进制） | 数据项 | 数据类型 | 字节数 | 说明 | 格式 | 适用型号 |
|----------------|--------|----------|--------|------|------|----------|
| 23A0-23A1 | Fondamental | Float 32bits | - | V | F88 | P127 |
| 23A2 | Harmonic distortion percentage | 10000 | 1 | 0.01% | F1 | P127 |
| 23A3 | Harmonic 2 | 10000 | 1 | 0.01% | F1 | P127 |
| 23A4 | Harmonic 3 | 10000 | 1 | 0.01% | F1 | P127 |
| 23A5 | Harmonic 4 | 10000 | 1 | 0.01% | F1 | P127 |
| 23A6 | Harmonic 5 | 10000 | 1 | 0.01% | F1 | P127 |
| 23A7 | Harmonic 6 | 10000 | 1 | 0.01% | F1 | P127 |
| 23A8 | Harmonic 7 | 10000 | 1 | 0.01% | F1 | P127 |
| 23A9 | Harmonic 8 | 10000 | 1 | 0.01% | F1 | P127 |
| 23AA | Harmonic 9 | 10000 | 1 | 0.01% | F1 | P127 |
| 23AB | Harmonic 10 | 10000 | 1 | 0.01% | F1 | P127 |
| 23AC-23B9 | Reserve | - | - | - | - | - |
| 23BA | Angle Vc^Ic or Uca^Ib | 0-65534 | 1 | 360°/65536 | F1 | P127 |
| 23BB | Angle Vc^Iam or Uca^Iam | 0-65534 | 1 | 360°/65536 | F1 | P127 |
| 23BC-23BD | RMS | Float 32bits | - | V | F88 | P127 |
| 23BE | Reserved | - | - | - | - | - |
| 23BF | K factor | 0-65534 | 1 | 0.01% | F1 | P127 |

### 功率与电能参数

| 地址（十六进制） | 数据项 | 数据类型 | 字节数 | 说明 | 格式 | 适用型号 |
|----------------|--------|----------|--------|------|------|----------|
| 23C0-23C1 | Active Power | Float 32bits | - | W | F88 | P127 |
| 23C2-23C3 | Reactive Power | Float 32bits | - | VAR | F88 | P127 |
| 23C4-23C5 | Apparent power | Float 32bits | - | VA | F88 | P127 |
| 23C6 | Displacement power factor | -100 to 100 | 1 | 0.01 | F2 | P127 |
| 23C7 | Reserve | 10000 | 1 | 0.01% | F1 | P127 |
| 23C8-23C9 | Positive active energy | Float 32 bits | - | W h | F88 | P127 |
| 23CA-23CB | Negative active energy | Float 32 bits | - | W h | F88 | P127 |
| 23CC-23CD | Positive reactive energy | Float 32 bits | - | VAR h | F88 | P127 |
| 23CE-23CF | Negative reactive energy | Float 32 bits | - | VAR h | F88 | P127 |
| 23D0-23D3 | Energy time origin | Private format date | - | - | F97 | P127 |
| 23D4-23FF | Reserved | - | - | - | - | - |

---

# 3.2 General remote parameters

## 3.2.1 Page 1H - General remote parameters (part 1)

### 远程设置与通信参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 0100 | Remote setting | Address of front port: MODBUS | 1 - 255 | 1 | - | F1 | 1 | · | · | · |
| 0101 | | Language | 0 - 14 | - | - | F63 | - | · | · | · |
| 0102 | | Password, ASCII digits 1 and 2 | 32 - 127 | 1 | - | F10 | AA | · | · | · |
| 0103 | | Password, ASCII digits 3 and 4 | 32 - 127 | 1 | - | F10 | AA | · | · | · |
| 0104 | OP Parameters | Rated frequency | 50 - 60 | 10 | Hz | F1 | 50 | · | · | · |
| 0105 | General Options | Phase and Earth labels | 0 - 1 - 2 | 1 | - | F85 | 0 | · | · | · |
| 0106-0108 | | Free (not used) | - | - | - | - | - | - | - | - |
| 0109 | | Default display | 0 - 4 | 1 | - | F26 | 4 | | · | · |
| 010A | | User reference, ASCII digits 1 and 2 | 32 - 127 | 1 | - | F10 | AL | · | · | · |
| 010B | | User reference, ASCII digits 3 and 4 | 32 - 127 | 1 | - | F10 | ST | · | · | · |
| 010C | | Number of the default records to be displayed | 1- 25 | 1 | - | F31A | 25 | · | · | · |
| 010D | | Inputs mode configuration (edge or level), part 2 | - | 1 | - | F54A | - | · | · | · |
| 010E | | Maintenance Mode | 0 - 1 | 1 | - | F24 | 0 | · | · | · |
| 010F | | Digital inputs signal type: AC- DC | 0 - 1 | 1 | - | F51 | 1 | · | · | · |

### 断路器监测参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 0110 | CB monitoring measurements | CB operations number | - | 1 | - | F1 | - | | · | · |
| 0111 | | CB operating time | - | 1 | 10ms | F1 | - | | · | · |
| 0112-0113 | | Switched square Amps phase A summation | - | - | $A^n$ | F18 | - | | · | · |
| 0114-0115 | | Switched square Amps phase B summation | - | - | $A^n$ | F18 | - | | · | · |
| 0116-0117 | | Switched square Amps phase C summation | - | - | $A^n$ | F18 | - | | · | · |
| 0118 | | Circuit breaker closing time | - | 1 | 10ms | F1 | - | | · | · |

### 数字输入参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 0119 | Digital input | Digital input 1, part 2 | - | 1 | - | F15A | - | · | · | · |
| 011A | | Digital input 2, part 2 | - | 1 | - | F15A | - | · | · | · |
| 011B | | Digital input 3, part 2 | - | 1 | - | F15A | - | · | · | · |
| 011C | | Digital input 4, part 2 | - | 1 | - | F15A | - | · | · | · |
| 011D | | Digital input 5, part 2 | - | 1 | - | F15A | - | | · | · |
| 011E | | Digital input 6, part 2 | - | 1 | - | F15A | - | | · | · |
| 011F | | Digital input 7, part 2 | - | 1 | - | F15A | - | | · | · |

### CT 变比参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 0120 | Ratios CT | Primary phase CT | 1 - 9999 | 1 | A | F1 | 1 | | · | · |
| 0121 | | Secondary phase CT | 1 or 5 | - | A | F1 | 1 | | · | · |
| 0122 | | Primary earth CT | 1 - 9999 | 1 | A | F1 | 1 | · | · | · |
| 0123 | | Secondary earth CT | 1 or 5 | - | A | F1 | 1 | · | · | · |

### VT 变比参数

**换算要点摘要**：
- 57-130V 工作范围：一次侧单位为 10V，二次侧单位为 100mV
- 220-480V 工作范围：一次侧单位为 V，二次侧单位为 100mV

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 0124-0125 | Ratios VT | Primary phase VT (57-130V range) | 10 - 100000 | 1 | 10V | F18A | 100V | | | · |
| | | Primary phase VT (220-480V range) | 220 - 480 | 1 | V | F18A | 220V | | | · |
| 0126 | | Secondary phase VT (57-130V range) | 570 -1300 | 1 | 100mV | F1 | 100V | | | · |
| | | Secondary phase VT (220-480V range) | 2200 | 1 | 100mV | F1 | 220V | | | · |
| 0127 | Scheme VTs connection | VTs connection mode: 3Vpn, 2Vpp+Vr, 2Vpn+Vr | 0, 2, 4 | - | - | F7 | 0 | | | · |
| 0128-0129 | | Primary earth VT (57-130V range) | 10 - 100000 | 1 | 10V | F18A | 100V | · | · | · |
| | | Primary earth VT (220-480V range) | 220 - 480 | 1 | V | F18A | 220V | · | · | · |
| 012A | | Secondary earth VT (57-130V range) | 570 -1300 | 1 | 100mV | F1 | 100V | · | · | · |
| | | Secondary earth VT (220-480V range) | 2200 | 1 | 100mV | F1 | 220V | · | · | · |

### 通信参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 012E | Communication | Communication speed (Baud): IEC 60870-5-103 DNP3 | 0 - 10 - 5 | 1 | - | F53 | 14 | | | |
| 012F | | Date format | 0 - 1 | 1 | - | F52 | 0 | • | • | • |
| 0130 | | Communication speed (Baud) | 0 - 7 | 1 | - | F4 | 6 | • | • | • |
| 0131 | | Parity | 0 - 2 | 1 | - | F5 | 0 | • | • | • |
| 0132 | | Address of rear port: DNP3 / IEC 60870-5-103 | 1-59999 / 1-255 | 1 | - | F1 | 1 | • | • | • |
| 0133 | | Stop bits | 0 - 1 | 1 | - | F29 | 0 | • | • | • |
| 0134 | | COM available info | 0 - 15 | 1 | - | F30 | 1 | • | • | • |

### 配置组与 LED 参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 0135 | Configuration group | Active group | 1 - 8 / 1 - 2 | 1 | - | F55 | 1 | | | • |
| 0136 | LED | Led 5, part 1 | - | 1 | - | F19 | 0 | • | • | • |
| 0137 | | Led 6, part 1 | - | 1 | - | F19 | 0 | • | • | • |
| 0138 | | Led 7, part 1 | - | 1 | - | F19 | 0 | • | • | • |
| 0139 | | Led 8, part 1 | - | 1 | - | F19 | 0 | • | • | • |
| 013A | | Led 5, part 2 | - | 1 | - | F19A | 0 | • | • | • |
| 013B | | Led 6, part 2 | - | 1 | - | F19A | 0 | • | • | • |
| 013C | | Led 7, part 2 | - | 1 | - | F19A | 0 | • | • | • |
| 013D | | Led 8, part 2 | - | 1 | - | F19A | 0 | • | • | • |
| 013E | | Led 5, part 3 | - | 1 | - | F19B | 0 | • | • | • |
| 013F | | Led 6, part 3 | - | 1 | - | F19B | 0 | • | • | • |
| 0140 | | Led 7, part 3 | - | 1 | - | F19B | 0 | • | • | • |
| 0141 | | Led 8, part 3 | - | 1 | - | F19B | 0 | • | • | • |

### 数字输入配置与输出继电器参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 0142 | Digital inputs configuration | Inputs mode configuration (edge or level) | - | - | - | F54 | - | • | • | • |
| 0143 | | Inputs sense configuration (High or Low) | - | 1 | - | F47 | 0 | • | • | • |
| 0144 | Digital input | Digital input 6, part 1 | - | 1 | - | F15 | 0 | | • | • |
| 0145 | | Digital input 7, part 1 | - | 1 | - | F15 | 0 | | • | • |
| 0146 | | Digital input 1, part 1 | - | 1 | - | F15 | 0 | • | • | • |
| 0147 | | Digital input 2, part 1 | - | 1 | - | F15 | 0 | • | • | • |
| 0148 | | Digital input 3, part 1 | - | 1 | - | F15 | 0 | • | • | • |
| 0149 | | Digital input 4, part 1 | - | 1 | - | F15 | 0 | • | • | • |
| 014A | | Digital input 5, part 1 | - | 1 | - | F15 | 0 | | • | • |
| 014B | Output relays | Output relays: Broken conductor | - | 1 | - | F14 | 0 | | • | • |
| 014C | | Output relays: Breaker failure | - | 1 | - | F14 | 0 | | • | • |
| 014D | Protection 37 | Output relays: tl< | - | 1 | - | F14 | 0 | | • | • |
| 014E | Alarm | Self reset start protection alarms enable / disable | 0 - 1 | 1 | - | F24 | 0 | • | • | • |
| 014F | Protection 49 | Output relays: Thermal overload alarm(θ alarm) | - | 1 | - | F14 | 0 | | • | • |
| 0150 | | Output relays: Thermal overload tripping (θ trip) | - | 1 | - | F14 | 0 | | • | • |
| 0151 | Circuit breaker | Output relays: Switch on to fault, circuit breaker tripping & SOTF/TOR | - | 1 | - | F14A | 0 | | • | • |
| 0152 | | Output relays: tAUX 1 | - | 1 | - | F14 | 0 | • | • | • |
| 0153 | | Output relays: tAUX 2 | - | 1 | - | F14 | 0 | • | • | • |
| 0154 | | Output relays: circuit breakers alarms | - | 1 | - | F14 | 0 | | • | • |
| 0155 | | Output relays: Trip circuit supervision | - | 1 | - | F14 | 0 | | • | • |

### 输出继电器与保护功能配置（续）

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 0156 | Output Relays | Fail safe and inversion relays | - | 1 | - | F56 | 0 | • | • | • |
| 0157 | | Conf. Block relay on I> start | 0 - 1 | 1 | - | F24 | 0 | | • | • |
| 0158 | | Conf. Block relay on Ie> start | 0 - 1 | 1 | - | F24 | 0 | | • | • |
| 0159 | | Output relays: tIA> | - | 1 | - | F14 | 0 | | • | • |
| 015A | | Output relays: tIB> | - | 1 | - | F14 | 0 | | • | • |
| 015B | | Output relays: tIC> | - | 1 | - | F14 | 0 | | • | • |
| 015C | | RL1-RL8: configuration and latch | - | 1 | - | F27 | 0 | • | • | • |
| 015D | | Output relays: Trip output relay RL1 on RLx | - | 1 | - | F14 | 0 | • | • | • |
| 015E | Protection 67 | Output relays: tI> | - | 1 | - | F14 | 0 | | • | • |
| 015F | | Output relays: tI>> | - | 1 | - | F14 | 0 | | • | • |
| 0160 | | Output relays: tI>>> | - | 1 | - | F14 | 0 | | • | • |
| 0161 | Protection 67n | Output relays: tIe> | - | 1 | - | F14 | 0 | • | • | • |
| 0162 | | Output relays: tIe>> | - | 1 | - | F14 | 0 | • | • | • |
| 0163 | | Output relays: tIe>>> | - | 1 | - | F14 | 0 | • | • | • |
| 0164 | Protection 67 | Output relays: I> | - | 1 | - | F14 | 0 | | • | • |
| 0165 | | Output relays: I>> | - | 1 | - | F14 | 0 | | • | • |
| 0166 | | Output relays: I>>> | - | 1 | - | F14 | 0 | | • | • |
| 0167 | Protection 67n | Output relays: Ie> | - | 1 | - | F14 | 0 | • | • | • |
| 0168 | | Output relays: Ie>> | - | 1 | - | F14 | 0 | • | • | • |
| 0169 | | Output relays: Ie>>> | - | 1 | - | F14 | 0 | • | • | • |
| 016A | Recloser 79 | Output relays: recloser running | - | 1 | - | F14 | 0 | | • | • |
| 016B | | Output relays: definitive tripping & Recloser int. locked (conf.) | - | 1 | - | F14D | 0 | | • | • |

### 跳闸、断路器故障与闭锁逻辑参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 016C | Tripping | Conf. tripping on relay RL1, part 1 | - | 1 | - | F6 | 1 | • | • | • |
| 016D | Breaker Failure | Current Threshold | 2 -100 | 1 | 1/100 In | F1 | 2 | | • | • |
| 016E | Blocking Logic | Blocking logic 1, part 1 | - | 1 | - | F8 | 0 | • | • | • |
| 016F | | Blocking logic 2, part 1 | - | 1 | - | F8 | 0 | | • | • |
| 0170 | Broken Conductor | Brkn. Cond. operating mode | 0 - 1 | 1 | - | F24 | 0 | | • | • |
| 0171 | | Brkn. Cond. trip delay time | 0 - 14400 | 1 | s | F1 | 1 | | • | • |
| 0172 | | Brkn. Cond. limit | 20 - 100 | 1 | - | F1 | 100 | | • | • |
| 0173 | Cold Load PU | Operating mode | 0 - 1 | 1 | - | F24 | 0 | | • | • |
| 0174 | | Cold load start thresholds | - | 1 | - | F33 | 0 | | • | • |
| 0175 | | Percentage of desensitization | 20 - 800 | 1 | % | F1 | 100 | | • | • |
| 0176 | | Desensitising timer | 1 - 36000 | 1 | 100ms | F1 | 1 | | • | • |
| 0177 | Breaker failure | Breaker Failure operating mode | 0 - 1 | 1 | - | F24 | 0 | | • | • |
| 0178 | | Breaker failure delay time | 0 - 1000 | 1 | 10ms | F1 | 0 | | • | • |
| 0179 | Selectivity | Digital selectivity 1 | - | 1 | - | F40 | 0 | | • | • |
| 017A | | Digital selectivity 2 | - | 1 | - | F40 | 0 | | • | • |
| 017B | | tSel1 | 0 - 15000 | 1 | 10ms | F1 | 0 | | • | • |
| 017C | | tSel2 | 0 - 15000 | 1 | 10ms | F1 | 0 | | • | • |

### 扰动记录与断路器监测参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 017D | Disturbance | Pre-trigger time | 5 rec: 1 to 294 rec: 1 to 293 rec: 1 to 492 rec: 1 to 691 rec: 1 to 89 | 1 | 100ms | F1 | 1 | • | • | • |
| 017E | | Do not use: not available for compatibility reasons | - | - | - | - | - | - | - | - |
| 017F | | Config. Disturbance start | 0 - 1 | 1 | - | F32 | 0 | | • | • |
| 0180 | CB monitoring | CB open operating mode | 0 - 1 | 1 | - | F24 | 0 | | • | • |
| 0181 | | CB open time threshold | 5 - 100 | 5 | 10ms | F1 | 5 | | • | • |
| 0182 | | Operations number | 0 - 1 | 1 | - | F24 | 0 | | • | • |
| 0183 | | CB opening operations number threshold | 0 - 50000 | 1 | - | F1 | 0 | | • | • |
| 0184 | | CB switched Amps sum | 0 - 1 | 1 | - | F24 | 0 | | • | • |
| 0185 | | CB switched Amps sum threshold | - | - | $10^{E}6\ A^{n}$ | F1 | - | | • | • |
| 0186 | | Amps or square Amps | 1 - 2 | 1 | - | F1 | 1 | | • | • |
| 0187 | | Closing time threshold | 5 - 100 | 5 | 10ms | F1 | 5 | | • | • |
| 0188 | | Auxiliary timer 1 | 0 - 20000 | 1 | 10ms | F1 | 0 | • | • | • |
| 0189 | | Auxiliary timer 2 | 0 - 20000 | 1 | 10ms | F1 | 0 | • | • | • |
| 018A | | Max & average (current + voltage) time window selection | 5 - 10 - 15 - 30 - 60 | VT A | mn | F42 | 5 | | • | • |
| 018B | | CB open pulse duration | 10 - 500 | 1 | 10ms | F1 | 10 | • | • | • |
| 018C | | CB close pulse duration | 10 - 500 | 1 | 10ms | F1 | 10 | • | • | • |
| 018D | | CB close operating mode | 0 - 1 | 1 | - | F24 | 0 | | • | • |
| 018E | | CB supervision operating mode | 0 - 1 | 1 | - | F24 | 0 | | • | • |
| 018F | | Trip circuit time | 10 - 1000 | 1 | 10ms | F1 | - | | • | • |

### 闭锁逻辑、跳闸与辅助定时器参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 0190 | Blocking logic | Blocking logic 1, part 2 | - | 1 | - | F8A | 0 | | • | • |
| 0191 | | Blocking logic 2, part 2 | - | 1 | - | F8A | 0 | | • | • |
| 0192 | Tripping | Conf. tripping on relay RL1, part 2 | - | 1 | - | F6A | 0 | | • | • |
| 0193 | | Auxiliary timer 3 | 0 - 20000 | 1 | 10ms | F1 | 0 | | • | • |
| 0194 | | Auxiliary timer 4 | 0 - 20000 | 1 | 10ms | F1 | 0 | • | • | • |
| 0195-019C | | Do not use (Courier description) | - | - | - | - | - | - | - | - |

### 保护功能输出继电器参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 019D | Protection 67n | Output relays: Ie> reverse | - | 1 | - | F14 | 0 | • | • | • |
| 019E | | Output relays: Ie>> reverse | - | 1 | - | F14 | 0 | • | • | • |
| 019F | | Output relays: Ie>>> reverse | - | 1 | - | F14 | 0 | • | • | • |
| 01A0 | Protection 32n | Output relays: Pe/Iecos> | - | 1 | - | F14 | 0 | • | • | • |
| 01A1 | | Output relays: tPe/Iecos> | - | 1 | - | F14 | 0 | • | • | • |
| 01A2 | | Output relays: Pe/Iecos>> | - | 1 | - | F14 | 0 | • | • | • |
| 01A3 | | Output relays: tPe/Iecos>> | - | 1 | - | F14 | 0 | • | • | • |
| 01A4 | Protection 59 | Output relays: U> | - | 1 | - | F14 | 0 | | | • |
| 01A5 | | Output relays: tU> | - | 1 | - | F14 | 0 | | | • |
| 01A6 | | Output relays: U>> | - | 1 | - | F14 | 0 | | | • |
| 01A7 | | Output relays: tU>> | - | 1 | - | F14 | 0 | | | • |
| 01A8 | Protection 59N | Output relays: Ue>>> | - | 1 | - | F14 | 0 | • | • | • |
| 01A9 | | Output relays: tUe>>> | - | 1 | - | F14 | 0 | • | • | • |
| 01AA | Protection 67 | Output relays: I> reverse | - | 1 | - | F14 | 0 | | • | • |
| 01AB | | Output relays: I>> reverse | - | 1 | - | F14 | 0 | | • | • |
| 01AC | | Output relays: I>>> reverse | - | 1 | - | F14 | 0 | | • | • |
| 01AD | Protection 27 | Output relays: U< | - | 1 | - | F14 | 0 | | | • |
| 01AE | | Output relays: tU< | - | 1 | - | F14 | 0 | | | • |
| 01AF | | Output relays: U<< | - | 1 | - | F14 | 0 | | | • |
| 01B0 | | Output relays: tU<< | - | 1 | - | F14 | 0 | | | • |
| 01B1 | Protection 46 | Output relays: I2> | - | 1 | - | F14 | 0 | | • | • |
| 01B2 | | Output relays: tI2> | - | 1 | - | F14 | 0 | | • | • |
| 01B3 | | Output relays: I2>> | - | 1 | - | F14 | 0 | | • | • |
| 01B4 | | Output relays: tI2>> | - | 1 | - | F14 | 0 | | • | • |
| 01B5 | | Output relays: I2>>> | - | 1 | - | F14 | 0 | | • | • |
| 01B6 | | Output relays: tI2>>> | - | 1 | - | F14 | 0 | • | • | • |

### 布尔方程参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 01DF | Boolean Equations | Tripping equation A time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 01E0 | | Reset equation A time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 01E1 | | Output relays: tEqu. A | - | - | - | F14 | 0 | | • | • |
| 01E2 | | Tripping equation B time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 01E3 | | Time reset equation B time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 01E4 | | Output relays: tEqu. B | - | - | - | F14 | 0 | | • | • |
| 01E5 | | Tripping equation C time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 01E6 | | Reset equation C time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 01E7 | | Output relays: tEqu. C | - | - | - | F14 | 0 | | • | • |
| 01E8 | | Tripping equation D time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 01E9 | | Reset equation D time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 01EA | | Output relays: tEqu. D | - | - | - | F14 | 0 | | • | • |
| 01EB | | Output relays: tAUX 3 & tAUX 4 | - | 1 | - | F14B | 0 | • | • | • |
| 01EC | | Output relays: Control Trip & Control Close | - | 1 | - | F14C | 0 | • | • | • |
| 01ED | | Output relays: I< | - | - | - | F14 | 0 | | • | • |
| 01EE | | Output relays: Group 2 active | - | - | - | F14 | - | • | • | • |

### LED 配置参数（续）

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 01EF | LED | Led 5, part 4 | - | 1 | - | F19C | 0 | • | • | • |
| 01F0 | | Led 6, part 4 | - | 1 | - | F19C | 0 | • | • | • |
| 01F1 | | Led 7, part 4 | - | 1 | - | F19C | 0 | • | • | • |
| 01F2 | | Led 8, part 4 | - | 1 | - | F19C | 0 | • | • | • |
| 01F3 | | Obsolete | - | - | - | - | - | - | - | - |
| 01F4 | | Obsolete | - | - | - | - | - | - | - | - |
| 01F5 | | Self-reset LEDs on fault | 0 - 1 | 1 | - | F24 | 1 | • | • | • |
| 01F6 | | Temporal opening for Rolling Subperiod | 1 - 60 | 1 | mn | F1 | 1 | | • | • |
| 01F7 | | Number of Subperiods considered | 1 - 24 | 1 | - | F1 | 1 | | • | • |
| 01F8 | | Switch onto Fault (SOTF) | 0 - 32771 | 1 | - | F58 | 1 | | • | • |
| 01F9 | | SOTF time | 0 - 500 | 1 | ms | F1 | 100 | | • | • |
| 01FA | 51V function | 51V configuration | 0 - 3 | 1 | - | F59 | 0 | | | • |

### V2> 与 V2>> 参数

**换算要点摘要**：
- 57-130V 工作范围：单位为 100mV
- 220-480V 工作范围：单位为 100mV

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 01FB | V2> value | 57-130V operating range | 30 -2000 | 1 | 100mV | F1 | 130 | | | • |
| | | 220-480V operating range | 200 -7200 | 5 | 100mV | F1 | 480 | | | • |
| 01FC | V2>> value | 57-130V operating range | 30 -2000 | 1 | 100mV | F1 | 1300 | | | • |
| | | 220-480V operating range | 200 -7200 | 5 | 100mV | F1 | 4800 | | | • |

### VTS 与 U< 闭锁频率保护参数

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 | P125 | P126 | P127 |
|----------------|-----|------|--------|------|------|------|--------|------|------|------|
| 01FD | VTS function | VTS configuration | 0 – 7 | 1 | - | F60 | 0 | | | • |
| 01FE | | VTS conv. directional to non-dir. | 0-FFFFh | 1 | - | F65 | FFFh | | | • |
| 01FF | U< blocking frequency protection | 57-130V operating range | 50 -1300 | 1 | 100mV | F1 | 50 | | | • |
| | | 220-480V operating range | 200 - 4800 | 5 | 100mV | F1 | 200 | | | • |

## 3.2 General Remote Parameters

### 3.2.1 Page 1H - General Remote Parameters (Part 1)

This section details the remote parameters accessible on Page 1H of the device, covering configuration, disturbance recording, cold load pickup, LED indicators, output relays, tripping, automation, communication ports, digital inputs, and other general settings.

#### Configuration and Disturbance Parameters

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0600 | Configuration | Alarms inhibition part1 | | | | F64 | 1FF C | • | • | • |
| 0601 | | Phase rotation | 0-1 | 1 | | F66 | 0 | | • | • |
| 0602 | | Alarms inhibition part 2 | | | | F64A | FF | • | • | • |
| 0603 | | Alarms inhibition part 3 | | | | F64B | 0 | • | • | • |
| 0604 | Disturbance | Disturbances record number | 1 - 5 | 1 | | F1 | 5 | • | • | • |
| 0605 | Cold Load PU | Cold load start mode | 0 - 3 | 1 | | F87 | 1 | | • | • |
| 0606-060B | | Reserved | | | | | | | | |

#### LED Configuration (Parts 5-8)

| Address (hex) | Group | Description | Step | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 060C | LED | Led 5, part 5 | 1 | F19D | 0 | | | • |
| 060D | | Led 6, part 5 | 1 | F19D | 0 | | | • |
| 060E | | Led 7, part 5 | 1 | F19D | 0 | | | • |
| 060F | | Led 8, part 5 | 1 | F19D | 0 | | | • |
| 0658 | LED | Led 5, part 6 | 1 | F19E | 0 | | • | • |
| 0659 | | Led 6, part 6 | 1 | F19E | 0 | | • | • |
| 065A | | Led 7, part 6 | 1 | F19E | 0 | | • | • |
| 065B | | Led 8, part 6 | 1 | F19E | 0 | | • | • |
| 065C | | Led 5, part 7 | 1 | F19F | 0 | | • | • |
| 065D | | Led 6, part 7 | 1 | F19F | 0 | | • | • |
| 065E | | Led 7, part 7 | 1 | F19F | 0 | | • | • |
| 065F | | Led 8, part 7 | 1 | F19F | 0 | | • | • |
| 06A0 | LED | Led 5, part 8 | | | F19G | 0 | | • | • |
| 06A1 | | Led 6, part 8 | | | F19G | 0 | | • | • |
| 06A2 | | Led 7, part 8 | | | F19G | 0 | | • | • |
| 06A3 | | Led 8, part 8 | | | F19G | 0 | | • | • |

#### Output Relays Configuration

This section defines the mapping of protection and control functions to physical output relays. All entries in this group have a step of 1, format F14, and a default value of 0.

| Address (hex) | Group | Description | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0610 | Output relays | Output relays: P> | | | • |
| 0611 | | Output relays: tP> | | | • |
| 0612 | | Output relays: P>> | | | • |
| 0613 | | Output relays: tP>> | | | • |
| 0614 | | Output relays: f1 | | | • |
| 0615 | | Output relays: tf1 | | | • |
| 0616 | | Output relays: f2 | | | • |
| 0617 | | Output relays: tf2 | | | • |
| 0618 | | Output relays: f3 | | | • |
| 0619 | | Output relays: tf3 | | | • |
| 061A | | Output relays: f4 | | | • |
| 061B | | Output relays: tf4 | | | • |
| 061C | | Output relays: f5 | | | • |
| 061D | | Output relays: tf5 | | | • |
| 061E | | Output relays: f6 | | | • |
| 061F | | Output relays: tf6 | | | • |
| 0620 | | Output relays: F out | | | • |
| 0621 | | Output relays: Input 1 | | | • |
| 0622 | | Output relays: Input 2 | | | • |
| 0623 | | Output relays: Input 3 | | | • |
| 0624 | | Output relays: Input 4 | | | • |
| 0625 | | Output relays: Input 5 | | | • |
| 0626 | | Output relays: Input 6 | | | • |
| 0627 | | Output relays: Input 7 | | | • |
| 0628 | | Output relays: VTS | | | • |
| 0629 | | Output relays: Input 8 | | | • |
| 062A | | Output relays: Input 9 | | | • |
| 062B | | Output relays: Input A | | | • |
| 062C | | Output relays: Input B | | | • |
| 062D | | Output relays: Input C | | | • |
| 0685 | Output relays | Output relays: tAux 5 | | • | • |
| 0686 | | Output relays: tAux 6 | | • | • |
| 0687 | | Output relays: tAux 7 | | • | • |
| 068D | Output relays | Output relays: le_d> | | • | • |
| 068E | | Output relays: tle_d> | | • | • |
| 068F | | reverse | | • | • |
| 0690 | | Output relays: [79] Ext.Lock. | | • | • |
| 0691 | | Output relays: 51V | | | • |
| 06AA | Output relays | Output relays: CTS | | | • |
| 06B0 | Output relays | Output relays: df/dt1 | | | • |
| 06B1 | | Output relays: df/dt2 | | | • |
| 06B2 | | Output relays: df/dt3 | | | • |
| 06B3 | | Output relays: df/dt4 | | | • |
| 06B4 | | Output relays: df/dt5 | | | • |
| 06B5 | | Output relays: df/dt6 | | | • |
| 06C0 | Output relays | Output relays: P< | | | • |
| 06C1 | | Output relays: tP< | | | • |
| 06C2 | | Output relays: P<< | | | • |
| 06C3 | | Output relays: tP<< | | | • |
| 06C4 | | Output relays: Q> | | | • |
| 06C5 | | Output relays: tQ> | | | • |
| 06C6 | | Output relays: Q>> | | | • |
| 06C7 | | Output relays: tQ>> | | | • |
| 06C8 | | Output relays: Q< | | | • |
| 06C9 | | Output relays: tQ< | | | • |
| 06CA | | Output relays: Q<< | | | • |
| 06CB | | Output relays: tQ<< | | | • |
| 06CC | | Output relays: Comm. order 1 | | | • |
| 06CD | | Output relays: Comm. order 2 | | | • |
| 06CE | | Output relays: Comm. order 3 | | | • |
| 06CF | | Output relays: Comm. order 4 | | | • |
| 06D7 | Output relays | Output relays: le_d>> | | • | • |
| 06D8 | | Output relays: tle_d>> | | • | • |
| 06D9 | | Output relays: V2> | | • | • |
| 06DA | | Output relays:tV2> | | • | • |
| 06DB | | Output relays: V2>> | | • | • |
| 06DC | | Output relays:tV2>> | | • | • |
| 06DD | | Output relays:tle_R_d>> | | • | • |

#### Tripping Configuration

| Address (hex) | Group | Description | Step | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 062E | Tripping | Conf. tripping on relay RL1, part 4 | 1 | F6C | 0 | | • | • |
| 062F | | Conf. tripping on relay RL1, part 4 | 1 | F6D | 0 | | • | • |
| 0636 | Tripping | Conf. tripping on relay RL1, part 3 | 1 | F6B | 0 | | • | • |

#### Automation and Blocking Logic

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0630 | Automation | Inrush validation | 0 - 1 | 1 | | F24 | 0 | | | • |
| 0631 | | Inrush blocking selection | | | | F83 | 0 | | | • |
| 0632 | | Inrush harmonic 2 ratio | 100-350 | 1 | 0.1% | F1 | 200 | | | • |
| 0633 | | tlnrush_reset | 0 - 200 | 10 | 10ms | F1 | 0 | | | • |
| 0634 | | Blocking logic 1, part 3 | | 1 | | F8B | 0 | | | • |
| 0635 | | Blocking logic 2, part 3 | | 1 | | F8B | 0 | | | • |
| 0637 | Tripping | VTS delay time | 0 10000 | 1 | 10ms | F1 | 20 | | | • |
| 069E | Automation/SOTF | SOTF source activation | 0 - 127 | 1 | | F82 | 1B | | • | • |
| 06AE | Blocking Logic | Blocking logic 1, part 4 | | 1 | | F8C | 0 | | | • |
| 06AF | | Blocking logic 2, part 4 | | 1 | | F8C | 0 | | | • |

#### Boolean Equations and Auxiliary Timers

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0640 | Boolean Equations | Tripping equation E time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 0641 | | Reset equation E time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 0642 | | Output relays: tEqu. E | | | | F14 | 0 | | • | • |
| 0643 | | Tripping equation F time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 0644 | | Time reset equation F time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 0645 | | Output relays: tEqu. F | | | | F14 | 0 | | • | • |
| 0646 | | Tripping equation G time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 0647 | | Reset equation G time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 0648 | | Output relays: tEqu. G | | | | F14 | 0 | | • | • |
| 0649 | | Tripping equation H time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 064A | | Reset equation H time | 0 - 60000 | 1 | 10ms | F1 | 0 | | • | • |
| 064B | | Output relays: tEqu. H | | | | F14 | 0 | | • | • |
| 064C-064D | | Auxiliary timer 5 | 0 - 2 000 000 | 1 | 10ms | F18A | 0 | | • | • |
| 064E-064F | | Auxiliary timer 6 | 0 - 2 000 000 | 1 | 10ms | F18A | 0 | | • | • |
| 0650-0651 | | Auxiliary timer 7 | 0 - 2 000 000 | 1 | 10ms | F18A | 0 | | • | • |
| 0653 | | Auxiliary timer 8 (Option) | 0 - 20000 | 1 | 10ms | F1 | 0 | | | • |
| 0654 | | Auxiliary timer 9 (Option) | 0 - 20000 | 1 | 10ms | F1 | 0 | | | • |
| 0655 | | Auxiliary timer A (Option) | 0 - 20000 | 1 | 10ms | F1 | 0 | | | • |
| 0656 | | Auxiliary timer B (Option) | 0 - 20000 | 1 | 10ms | F1 | 0 | | | • |
| 0657 | | Auxiliary timer C (Option) | 0 - 20000 | 1 | 10ms | F1 | 0 | | | • |

#### Communication Port 2 (Option)

| Address (hex) | Group | Description | Values range | Step | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0660 | Communication port 2 (Option) | Communication speed (Baud) | 0 - 7 | 1 | F4 | 6 | • | • | • |
| 0661 | | Parity | 0 - 2 | 1 | F5 | 0 | • | • | • |
| 0662 | | Stop bits | 0 - 1 | 1 | F29 | 0 | • | • | • |
| 0663 | | Address of rear port 2: MODBUS IEC 60870-5-103 DNP3 | 1 - 255 / 1 - 254 / 1 - 59999 | 1 | F1 | 1 | • | • | • |
| 0664 | | IEC870-5-103 only: source setting group for copy | 1 - 8 | 1 | F55 | 1 | | | • |
| 0665 | | IEC870-5-103 only: destination setting group for copy | 1 - 8 | 1 | F55 | 2 | | | • |

#### IEC 60870-5-103 Protocol Configuration

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0666 | IEC870-5-103 port 1 | IEC870-5-103 only: Spontaneous event enabling | 0 - 3 | 1 | | F74 | 3 | • | • | • |
| 0667 | | IEC870-5-103: Measurements enabling | 0 - 7 | 1 | | F75 | 3 | • | • | • |
| 0668 | | IEC870-5-103 Measurements/Commands Blocking | 0 - 3 | 1 | | F78 | 0 | • | • | • |
| 0669 | | IEC870-5-103 Gl selection port 1 | 0 - 1 | 1 | | F93 | 0 | | | • |
| 066A | IEC870-5-103 | IEC870-5-103 command & setting write timeout | 1 - 300 | 1 | 100 ms | F1 | 2 | | | • |
| 066B | IEC870-5-103 port 2 | IEC870-5-103 only, port 2: Spontaneous event enabling | 0 - 3 | 1 | | F74 | 3 | | | • |
| 066C | | IEC870-5-103, port 2: Measurements enabling | 0 - 7 | 1 | | F75 | 3 | | | • |
| 066D | | IEC870-5-103, port 2: Measurements/Commands Blocking | 0 - 3 | 1 | | F78 | 0 | | | • |
| 066E | | IEC870-5-103, part 2: GI selection | 0 - 1 | 1 | | F93 | 0 | | | • |

#### Digital Inputs (Option)

| Address (hex) | Group | Description | Step | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0670 | Digital input (Option) | Digital input 8, part 1 | 1 | F15 | 0 | • | • | • |
| 0671 | | Digital input 9, part 1 | 1 | F15 | 0 | • | • | • |
| 0672 | | Digital input A, part 1 | 1 | F15 | 0 | • | • | • |
| 0673 | | Digital input B, part 1 | 1 | F15 | 0 | • | • | • |
| 0674 | | Digital input C, part 1 | 1 | F15 | 0 | | • | • |
| 0679 | | Digital input 8, part 2 | 1 | F15A | 0 | • | • | • |
| 067A | | Digital input 9, part 2 | 1 | F15A | 0 | • | • | • |
| 067B | | Digital input A, part 2 | 1 | F15A | 0 | • | • | • |
| 067C | | Digital input B, part 2 | 1 | F15A | 0 | • | • | • |
| 067D | | Digital input C, part 2 | 1 | F15A | 0 | | • | • |
| 0692 | Digital inputs | Digital input 1, part 3 | 0 | F15B | 0 | • | • | • |
| 0693 | | Digital input 2, part 3 | 0 | F15B | 0 | • | • | • |
| 0694 | | Digital input 3, part 3 | 0 | F15B | 0 | • | • | • |
| 0695 | | Digital input 4, part 3 | 0 | F15B | 0 | • | • | • |
| 0696 | | Digital input 5, part 3 | 0 | F15B | 0 | • | • | • |
| 0697 | | Digital input 6, part 3 | 0 | F15B | 0 | • | • | • |
| 0698 | | Digital input 7, part 3 | 0 | F15B | 0 | • | • | • |
| 0699 | | Digital input 8, part 3 | 0 | F15B | 0 | • | • | • |
| 069A | | Digital input 9, part 3 | 0 | F15B | 0 | • | • | • |
| 069B | | Digital input A, part 3 | 0 | F15B | 0 | • | • | • |
| 069C | | Digital input B, part 3 | 0 | F15B | 0 | • | • | • |
| 069D | | Digital input C, part 3 | 0 | F15B | 0 | • | • | • |

#### IRIG-B Synchronisation (Option)

| Address (hex) | Group | Description | Step | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0682 | IRIG-B Synch-ronisation (Option) | Date-and-time synchronisation mode | 1 | F76 | 0 | • | • | • |
| 0683 | | IRIG-B mode (Signal type) | 1 | F77 | 0 | | | • |

#### Output Relays (Optional Board)

| Address (hex) | Group | Description | Step | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0688 | Output relays (Optional board) | Output relays: tAux 8 | 1 | F14 | 0 | | | • |
| 0689 | | Output relays: tAux 9 | 1 | F14 | 0 | | | • |
| 068A | | Output relays: tAux A | 1 | F14 | 0 | | | • |
| 068B | | Output relays: tAux B | 1 | F14 | 0 | | | • |
| 068C | | Output relays: tAux C | 1 | F14 | 0 | | | • |

#### Connection and CTS Supervision

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 069F | Connexion | Vt protection | 0-1 | 1 | | F84 | 0 | | | • |
| 06A4 | CTS supervision | CTS operating mode | 0 - 1 | 1 | | F24 | 0 | | | • |
| 06A5 | | I2 / I1 threshold (futur use) | 20 - 100 | 1 | % | F1 | 20 | | | • |
| 06A6 | | Idiff threshold (futur use) | 10 - 90 | 1 | % | F1 | 50 | | | • |
| 06A7 | | Ie threshold | 8 - 100 | 1 | 1/100 In | F1 | 8 | | | • |
| 06A8 | | Ve threshold range A / range B | 5 - 220 / 20 - 880 | 1 / 5 | 0.1V / 0.1V | F1 / F1 | 50 / 200 | | | • |
| 06A9 | | t CTS timer | 0 - 10000 | 1 | 0.01 s | F1 | 20 | | | • |

#### General Configuration and Power Parameters

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 06AB | General Config | df/dt cycles number | 1 - 200 | 1 | | F1 | 5 | | | • |
| 06AC | | df/dt validations number | 1 - 12 | 1 | | F1 | 4 | | | • |
| 06AD | | >20 Hz/s df/dt block inhibition | 0 - 1 | 1 | | F24 | 0 | | | • |
| 06B6 | Ratios CTm | Primary CTm | 1 - 9999 | 1 | A | F1 | 1 | | | 2 |
| 06B7 | | Secondary CTm | 1 or 5 | | A | F1 | 1 | | | 2 |
| 06B8 | CTm connection | CTm1 connection | 0 - 3 | 1 | | F90 | 0 | | | 2 |
| 06B9 | | CTm2 connection | 0 - 3 | 1 | | F90 | 0 | | | 2 |
| 06BA | Power | Quadrant power | 1 - 4 | 1 | | F91 | 4 | | | 2 |

#### Input Mode and Group Changing

| Address (hex) | Group | Description | Values range | Step | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 06BC | | Inputs mode configuration (edge or level), part 3, | | 1 | F54B | 0 | • | • | • |
| 06BD | Group changing | Group number for digital input inactive | 1-8 | 1 | F55 | 1 | | | • |
| 06BE | | Group number for digital input active | 1-8 | 1 | F55 | 2 | | | • |
| 06BF | | Target group | 0-8 | 1 | F55 | 0 | | | • |

#### Communication Order Tempo and Td Demand

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 06D0 | Com order tempo | T comm. Order 1 | 10 - 60000 | 5 | 10ms | F1 | 10 | | | • |
| 06D1 | | T comm. Order 2 | 10 - 60000 | 5 | 10ms | F1 | 10 | | | • |
| 06D2 | | T comm. Order 3 | 10 - 60000 | 5 | 10ms | F1 | 10 | | | • |
| 06D3 | | T comm. Order 4 | 10 - 60000 | 5 | 10ms | F1 | 10 | | | • |
| 06D4 | Td demand | Iam Td demand | 0 - 20000 | 1 | 1/100% IN | F1 | 100 00 | | | • |
| 06D5 | | Ibm Td demand | 0 - 20000 | 1 | 1/100% IN | F96 | 0 | | | • |
| 06D6 | | Icm Td demand | 0 - 20000 | 1 | 1/100% IN | F96 | 0 | | | • |

---

## 3.3 Protection Groups Parameters

### 3.3.1 Page 2H - Setting Group 1 Remote Parameters

This section details the protection parameters for Setting Group 1, which are also mapped at page 24H.

#### Protection 50/51/67 (Overcurrent)

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0200 | Protection 50/51/67 | I> operating mode | 0 - 1 - 2 | 1 | | F24A | 0 | | · | · |
| 0201 | | I> value | 10 - 2500 | 1 | 1/100 In | F1 | 100 | | · | · |
| 0202 | | Trip time type I> | | | | F3 | 0 | | · | · |
| 0203 | | DMT Trip time I> | 0 - 15000 | 1 | 10ms | F1 | 0 | | · | · |
| 0204 | | TMS: I> trip time multiplier | 25 - 1500 | 1 | 0.001 | F1 | 25 | | · | · |
| 0205 | | K: I>trip time multiplier for RI type curve | 100 -10000 | 5 | 0.001 | F1 | 100 | | · | · |
| 0206 | | Reset time type: DMT / IDMT | 0 - 1 | 1 | | F34 | 0 | | · | · |
| 0207 | | DMT reset time I> | 0 - 10000 | 1 | 10ms | F1 | 100 | | · | · |
| 0208 | | RTMS: I> reset time multiplier | 25 - 3200 | 1 | 0.001 | F1 | 25 | | · | · |
| 0209 | | Torque (RCA) angle I^U> | 0 - 359 | 1 | Degree | F1 | 0 | | · | · |
| 020A | | Trip angle I^U> | 10 - 170 | 1 | Deg | F1 | 50 | | · | · |
| 020B | | Interlock I> | 0 - 1 | | | F24 | 0 | | · | · |
| 020C | | I>> operating mode | 0 - 1 - 2 | 1 | | F24A | 0 | | · | · |
| 020D | | I>> value | 50 - 4000 / 10 - 4000 | 1 | 1/100 In | F1 | 4000 | | · | · |
| 020E | | Trip time I>> | 0 - 15000 | 1 | 10ms | F1 | 0 | | · | · |
| 020F | | Torque (RCA) angle I^U>> | 0 - 359 | 1 | Degree | F1 | 0 | | · | · |
| 0210 | | Trip angle I^U>> | 10 - 170 | 1 | Degree | F1 | 50 | | · | · |
| 0211 | | I>>> operating mode | 0 - 1 - 2 - 3 | 1 | | F24A | 0 | | · | · |
| 0212 | | I>>>value | 50 - 4000 / 10 - 4000 | 1 | 1/100 In | F1 | 4000 | | · | · |
| 0213 | | Trip time I>>> | 0 - 15000 | 1 | 10ms | F1 | 0 | | · | · |
| 0214 | | Torque (RCA) angle I^U>>> | 0 - 359 | 1 | Degree | F1 | 0 | | · | · |
| 0215 | | Trip angle I^U>>> | 10 - 170 | 1 | Degree | F1 | 50 | | · | · |

#### Protection 50n/51n/67n (Earth Fault)

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0216 | Protection 50n/51n/67n | Ie> operating mode | 0 - 1 - 2 | 1 | | F24A | 0 | · | · | · |
| 0217 | | le> value (0.002-1 len) | 2 - 1000 | 1 | 1/1000len | F1 | 1000 | | · | · |
| | | le> value (0.01 - 1 len) | 10 - 1000 | 5 | 1/1000len | F1 | 10 | | · | · |
| | | le> value (0.1 - 25 len) | 10- 2500 | 1 | 1/100len | F1 | 2500 | | · | · |
| 0218 | | Trip time type le> | | | | F3 | 0 | | · | · |
| 0219 | | DMT Trip time le> | 0 - 15000 | 1 | 10ms | F1 | 0 | | · | · |
| 021A | | TMS: le> trip time multiplier | 25 - 1500 | 1 | 0.001 | F1 | 25 | | · | · |
| 021B | | K: le> trip time multiplier for RI type curve | 100 -10000 | 5 | 0.001 | F1 | 100 | | · | · |
| 021C | | Ie> reset time type DMT or IDMT | 0 - 1 | 1 | | F34 | | · | · | · |
| 021D | | DMT Reset time le> | 0 - 10000 | 1 | 10ms | F1 | 100 | | · | · |
| 021E | | RTMS: le> reset time multiplier | 25 - 3200 | 1 | 0.001 | F1 | 25 | | · | · |
| 021F | | Ue> value (57-130V) | 10 - 2600 | 1 | 1/10 V | F1 | 10 | | · | · |
| | | Ue> value (220-480V) | 40 - 7200 | 5 | 1/10 V | F1 | 7200 | | · | · |
| 0220 | | Torque (RCA) angle Ie^Ue> | 0 - 359 | 1 | Degree | F1 | 0 | | · | · |
| 0221 | | Trip angle Ie^Ue> | 10 - 170 | 1 | Degree | F1 | 50 | | · | · |
| 0222 | | Interlock le> | 0 - 1 | 1 | | F24 | 0 | | · | · |
| 0223 | | Ie>> operating mode | 0 - 1 - 2 | 1 | | F24A | 0 | | · | · |
| 0224 | | Ie>> value (0.002-1 len) | 2 - 1000 | 1 | 1/1000len | F1 | 1000 | | · | · |
| | | Ie>> value (0.01 - 8 len) | 10 - 8000 | 5 | 1/1000len | F1 | 8000 | | · | · |
| | | Ie>> value (0.1 - 40 len) | 50 - 4000 | 1 | 1/100len | F1 | 100 | | · | · |
| 0225 | | Trip time Ie>> | 0 - 15000 | 1 | 10ms | F1 | 0 | | · | · |
| 0226 | | Ue>>value (57-130V) | 10 - 2600 | 1 | 100mV | F1 | 2600 | • | • | • |
| | | Ue>>value (220-480V) | 40 - 9600 | 5 | 100mV | F1 | 9600 | • | • | • |
| 0227 | | Torque (RCA) angle le^Ue>> | 0 - 359 | 1 | Degree | F1 | 0 | • | • | • |
| 0228 | | Trip angle le^Ue>> | 10 -170 | 1 | Degree | F1 | 10 | • | • | • |
| 0229 | | le>>> operating mode | 0 - 1 - 2 - 3 | 1 | | F24A | 0 | • | • | • |
| 022A | | le>>>value (0.002-1 len) | 2 - 1000 | 1 | 1/1000len | F1 | 1000 | • | • | • |
| | | le>>>value (0.01 - 8 len) | 10 - 8000 | 5 | 1/1000len | F1 | 8000 | • | • | • |
| | | le>>>value (0.1 - 40 len) | 50 - 4000 | 1 | 1/100len | F1 | 100 | • | • | • |
| 022B | | Trip time le>>> | 0 - 15000 | 1 | 10ms | F1 | 0 | • | • | • |
| 022C | | Ue>>>value (57-130V) | 10 - 2600 | 1 | 100mV | F1 | 2600 | • | • | • |
| | | Ue>>>value (220-480V) | 40 - 9600 | 5 | 100mV | F1 | 9600 | • | • | • |
| 022D | | Torque (RCA) angle (le^Ue) >>> | 0 - 359 | 1 | Degree | F1 | 0 | • | • | • |
| 022E | | Trip angle (le^Ue) >>> | 10 - 170 | 1 | Degree | F1 | 10 | • | • | • |

#### Protection 49 (Thermal Overload)

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 022F | Protection 49 | θ alarm operating mode | 0 - 1 | 1 | | F24 | 0 | | • | • |
| 0230 | | θ alarm value | 50 - 200 | 1 | % | F1 | 90 | | • | • |
| 0231 | | Iθ> (nominal current thermal) | 10 - 320 | 1 | 1/100 | F1 | 10 | | • | • |
| 0232 | | K | 100 - 150 | 1 | 1/100 In | F1 | 105 | | • | • |
| 0233 | | Thermal overload time constant | 1 - 200 | 1 | Mn | F1 | 1 | | • | • |
| 0234 | | θ trip operating mode | 0 - 1 | 1 | | F24 | 0 | | • | • |
| 0235 | | θ trip value | 50 - 200 | 1 | % | F1 | 100 | | • | • |

#### Protection 37 (Undercurrent)

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0236 | Protection 37 | I< operating mode | 0 - 1 | 1 | | F24 | 0 | | • | • |
| 0237 | | I< value | 10 - 100 | 1 | 1/100 In | F1 | 10 | | • | • |
| 0238 | | Trip time I< | 0 - 15000 | 1 | 10ms | F1 | 0 | | • | • |

#### Protection 46 (Negative Sequence / Unbalance)

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0239 | Protection 46 | I2> operating mode | 0 - 1 | 1 | | F24 | 0 | | • | • |
| 023A | | I2> value | 10 -2500 | 1 | 1/100 In | F1 | 2500 | | • | • |
| 023B | | Trip time type I2> | | | | F3 | 0 | | • | • |
| 023C | | DMT trip time I2> | 0 - 15000 | 1 | 10ms | F1 | 0 | | • | • |
| 023D | | TMS: I2> trip time multiplier | 25 - 1500 | 1 | 0.001 | F1 | 25 | | • | • |
| 023E | | K: I2> trip time multiplier for RI type curve | 100-10000 | 5 | 1/1000 | F1 | 100 | | • | • |
| 023F | | I2 reset time type: DMT or IDMT | 0 - 1 | 1 | | F34 | 0 | | • | • |
| 0240 | | DMT reset time I2> | 4 - 10000 | 1 | 10ms | F1 | 4 | | • | • |
| 0241 | | RTMS: I2> reset time multiplier | 25 -3200 | 1 | 0.001 | F1 | 25 | | • | • |
| 0242 | | I2>> operating mode | 0 - 1 | 1 | | F24 | 0 | | • | • |
| 0243 | | I2>> value | 50 -4000 | 1 | 1/100 In | F1 | 4000 | | • | • |
| 0244 | | Trip time I2>> | 0 - 15000 | 1 | 10ms | F1 | 0 | | • | • |
| 0245 | | I2>>> operating mode | 0 - 1 | 1 | | F24 | 0 | | • | • |
| 0246 | | I2>>> value | 50 - 4000 | 1 | 1/100 In | F1 | 4000 | | • | • |
| 0247 | | Trip time I2>>> | 0 - 15000 | 1 | 10ms | F1 | 0 | | • | • |

#### Protection 27 (Undervoltage)

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 0248 | Protection 27 | U< operating mode | 0 - 1 - 2 | 1 | | F24B | 0 | | | • |
| 0249 | | U< value (57-130V) | 20 -1300 | 1 | 100mV | F1 | 50 | | | • |
| | | U< value (220-480V) | 100 - 4800 | 5 | 100mV | F1 | 200 | | | • |
| 024A | | Trip time U< | 0 - 60000 | 1 | 10ms | F1 | 0 | | | • |
| 024B | | U<< operating mode | 0 - 1 - 2 | 1 | | F24B | 0 | | | • |
| 024C | | U<< value (57-130V) | 20 -1300 | 1 | 100mV | F1 | 50 | | | • |
| | | U<< value (220-480V) | 100 - 4800 | 5 | 100mV | F1 | 200 | | | • |
| 024D | | Trip time U<< | 0 - 60000 | 1 | 10ms | F1 | 0 | | | • |

#### Protection 32n (Directional Earth Fault)

| Address (hex) | Group | Description | Values range | Step | Unit | Format | Def. value | P125 | P126 | P127 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 024E | Protection 32n | Pe> trip angle | 0 - 359 | 1 | | F1 | 0 | • | • | • |
| 024F | | 32n operating mode: Pe or leCos | 0 - 1 | 1 | | F24C | 0 | • | • | • |
| 0250 | | Pe> operating mode | 0 - 1 | 1 | | F24 | 0 | • | • | • |
| 0251 | | Pe> value (0.002-1 len / 57-130V) | 20 - 2000 | 2 | 10mW. len | F1 | 2000 | • | • | • |
| | | Pe> value (0.002-1 len / 220-480V) | 20 - 2000 | 2 | 10mW. len | F1 | 2000 | • | • | • |

# 3.3 保护组参数 (Protection Groups Parameters)

## 3.3.1 页面 2H - 设置组 1 远程参数

### 功率保护参数 (Pe> / Pe>>)

**功率保护**参数包括有功功率阈值、跳闸时间及复位时间配置，适用于不同电压范围。

| 地址 (hex) | 保护功能 | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|---------|------|-------|------|------|------|-------|
| 0252 | Pe> | 跳闸时间类型 Pe> | - | - | - | F3 | 0 |
| 0253 | Pe> | 跳闸时间 Pe> | 0 - 15000 | 1 | 10ms | F1 | 0 |
| 0254 | Pe> | TMS: Pe> 跳闸时间乘数 | 25 - 1500 | 1 | 0.001 | F1 | 25 |
| 0255 | Pe> | K: Pe> RI型曲线跳闸时间乘数 | 100 - 10000 | 5 | 0.001 | F1 | 100 |
| 0256 | Pe> | 复位时间类型 Pe>: DMT 或 IDMT | 0 - 1 | 1 | - | F34 | 0 |
| 0257 | Pe> | DMT 复位时间 Pe> | 0 - 10000 | 1 | 10ms | F1 | 4 |
| 0258 | Pe> | RTMS 复位时间 Pe> | 25 - 3200 | 1 | 1/1000 | F1 | 25 |
| 0259 | Pe>> | Pe>> 运行模式 | 0 - 1 | 1 | - | F24 | 0 |
| 025B | Pe>> | 跳闸时间 Pe>> | 0 - 15000 | 1 | 10ms | F1 | 0 |

### Pe> 值配置表

Pe> 值根据电压范围和 len 参数分为多个量程，单位包含 `10mW.len` 和 `W.len`。

| 量程范围 | 电压范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|---------|---------|-------|------|------|------|-------|
| 0.002-1 len | 57-130V | 20 - 2000 | 2 | 10mW.len | F1 | 2000 |
| 0.002-1 len | 220-480V | 100 - 8000 | 10 | 10mW.len | F1 | 8000 |
| 0.01-8 len | 57-130V | 100 - 16000 | 10 | 10mW.len | F1 | 16000 |
| 0.01-8 len | 220-480V | 400 - 64000 | 50 | 10mW.len | F1 | 64000 |
| 0.1-40 len | 57-130V | 10 - 800 | 1 | W.len | F1 | 800 |
| 0.1-40 len | 220-480V | 40 - 3200 | 5 | W.len | F1 | 3200 |

### Pe>> 值配置表

| 量程范围 | 电压范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|---------|---------|-------|------|------|------|-------|
| 0.002-1 len | 57-130V | 20 - 2000 | 2 | 10mW.len | F1 | 2000 |
| 0.002-1 len | 220-480V | 100 - 8000 | 10 | 10mW.len | F1 | 8000 |
| 0.01-8 len | 57-130V | 100 - 16000 | 10 | 10mW.len | F1 | 16000 |
| 0.01-8 len | 220-480V | 400 - 64000 | 50 | 10mW.len | F1 | 64000 |
| 0.1-40 len | 57-130V | 10 - 800 | 1 | W.len | F1 | 800 |
| 0.1-40 len | 220-480V | 40 - 3200 | 5 | W.len | F1 | 3200 |

### 无功电流保护 (IeCos> / IeCos>>)

**IeCos>** 和 **IeCos>>** 保护基于无功电流分量，支持 DMT 和 IDMT 跳闸特性。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 025C | IeCos> 运行模式 | 0 - 1 | 1 | - | F24 | 0 |
| 025E | 跳闸时间类型 IeCos> | - | - | - | F3 | 0 |
| 025F | DMT 跳闸时间 IeCos> | 0 - 15000 | 1 | 10ms | F1 | 0 |
| 0260 | TMS: IeCos> 跳闸时间乘数 | 25 - 1500 | 1 | 0.001 | F1 | 25 |
| 0261 | K: IeCos> RI型曲线跳闸时间乘数 | 100 - 10000 | 5 | 0.001 | F1 | 100 |
| 0262 | 复位时间类型 IeCos>: DMT 或 IDMT | 0 - 1 | 1 | - | F34 | 0 |
| 0263 | DMT 复位时间 IeCos> | 0 - 10000 | 1 | 10ms | F1 | 4 |
| 0264 | RTMS 复位时间 IeCos> | 25 - 3200 | 1 | 0.001 | F1 | 25 |
| 0265 | IeCos>> 模式 | 0 - 1 | 1 | - | F24 | 0 |
| 0267 | 跳闸时间 IeCos>> | 0 - 15000 | 1 | 10ms | F1 | 1 |

### IeCos> 值配置表

| 量程范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|---------|-------|------|------|------|-------|
| 0.002-1 len | 2 - 1000 | 1 | 1/1000 len | F1 | 1000 |
| 0.01-1 len | 10 - 8000 | 5 | 1/1000 len | F1 | 8000 |
| 0.1-25 len | 10 - 2500 | 1 | 1/100 len | F1 | 2500 |

### IeCos>> 值配置表

| 量程范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|---------|-------|------|------|------|-------|
| 0.002-1 len | 2 - 1000 | 1 | 1/1000 len | F1 | 1000 |
| 0.01-1 len | 10 - 8000 | 5 | 1/1000 len | F1 | 8000 |
| 0.1-25 len | 50 - 4000 | 1 | 1/100 len | F1 | 4000 |

### 过电压保护 (Protection 59)

**过电压保护** (ANSI 59) 提供两级阈值 U> 和 U>>，支持 57-130V 和 220-480V 两种电压范围。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 0268 | U> 运行模式 | 0 - 1 - 2 | 1 | - | F24B | 0 |
| 026A | 跳闸时间 U> | 0 - 60000 | 1 | 10ms | F1 | 0 |
| 026B | U>> 运行模式 | 0 - 1 - 2 | 1 | - | F24B | 0 |
| 026D | 跳闸时间 U>> | 0 - 60000 | 1 | 10ms | F1 | 0 |

### U> / U>> 值配置表

| 参数 | 电压范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----|---------|-------|------|------|------|-------|
| U> 值 | 57-130V | 20 - 2600 | 1 | 100mV | F1 | 2600 |
| U> 值 | 220-480V | 100 - 9600 | 5 | 100mV | F1 | 7200 |
| U>> 值 | 57-130V | 20 - 2600 | 1 | 100mV | F1 | 2600 |
| U>> 值 | 220-480V | 100 - 9600 | 1 | 100mV | F1 | 9600 |

### 中性点过电压保护 (Protection 59n)

**中性点过电压保护** (ANSI 59N) 监测 Ue>>> 参数。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 026E | Ue>>> 运行模式 | 0 - 1 | 1 | - | F24 | 0 |
| 0270 | 跳闸时间 Ue>>> | 0 - 60000 | 1 | 10ms | F1 | 0 |

### Ue>>> 值配置表

| 电压范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|---------|-------|------|------|------|-------|
| 57-130V | 10 - 2600 | 1 | 100mV | F1 | 2600 |
| 220-480V | 50 - 9600 | 5 | 100mV | F1 | 9600 |

### 自动重合闸 (Recloser 79)

**自动重合闸**功能 (ANSI 79) 配置包括死区时间、重合闸周期、抑制时间等参数。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 0271 | 重合闸信息 | 0 - 1 | 1 | - | F24 | 0 |
| 0272 | CB 位置激活 | 0 - 1 | 1 | - | F24 | 0 |
| 0273-0274 | 监视窗口 | 1 - 60000 | 1 | 10ms | F18A | 1 |
| 0275 | 外部闭锁输入 | 0 - 1 | 1 | - | F24 | 1 |
| 0276 | tAux1 周期配置 | 0 - 2222 | 1 | - | F57 | 1111 |
| 0277 | tAux2 周期配置 | 0 - 2222 | 1 | - | F57 | 1111 |
| 0278 | 死区时间 1 | 1 - 30000 | 1 | 10ms | F1 | 500 |
| 0279 | 死区时间 2 | 1 - 30000 | 1 | 10ms | F1 | 500 |
| 027A-027B | 死区时间 3 | 1 - 60000 | 1 | 10ms | F18A | 500 |
| 027C-027D | 死区时间 4 | 1 - 60000 | 1 | 10ms | F18A | 500 |
| 027E-027F | 恢复时间 | 2 - 60000 | 1 | 10ms | F18A | 500 |
| 0280-0281 | 抑制时间 | 2 - 60000 | 1 | 10ms | F18A | 500 |
| 0282 | 相故障重合闸周期 | 0 - 4 | 1 | - | F1 | 4 |
| 0283 | 接地故障重合闸周期 | 0 - 4 | 1 | - | F1 | 4 |

### 复位时间参数 (Reset Time)

| 地址 (hex) | 保护功能 | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|---------|------|-------|------|------|------|-------|
| 0284 | 复位时间 67N | DMT 复位时间 Ie>> | 0 - 10000 | 1 | 10ms | F1 | 4 |
| 0285 | 复位时间 67N | DMT 复位时间 Ie>> | 0 - 10000 | 1 | 10ms | F1 | 4 |
| 0286 | 复位时间 32N | DMT 复位时间 ICos>> | 0 - 10000 | 1 | 10ms | F1 | 4 |
| 0287 | 复位时间 32N | DMT 复位时间 Pe>> | 0 - 10000 | 1 | 10ms | F1 | 4 |

### 过电流保护 (Protection 50/51/67)

**过电流保护** (ANSI 50/51/67) 支持 I>> 参数配置。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 0288 | 跳闸时间类型 I>> | - | - | - | F3 | 0 |
| 0289 | TMS: I>> 跳闸时间乘数 | 25 - 1500 | 1 | 0.001 | F1 | 25 |
| 028A | K: I>> RI型曲线跳闸时间乘数 | 100 - 10000 | 5 | 0.001 | F1 | 100 |
| 028B | 复位时间类型: DMT / IDMT | 0 - 1 | 1 | - | F34 | 0 |
| 028C | DMT 复位时间 I>> | 0 - 10000 | 1 | 10ms | F1 | 4 |
| 028D | RTMS: I>> 复位时间乘数 | 25 - 3200 | 1 | 0.001 | F1 | 25 |

### 中性点过电流保护 (Protection 50n/51n/67n)

**中性点过电流保护** (ANSI 50N/51N/67N) 配置 Ie>> 参数。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 028E | 跳闸时间类型 Ie>> | - | - | - | F3 | 0 |
| 028F | TMS: Ie>> 跳闸时间乘数 | 25 - 1500 | 1 | 0.001 | F1 | 25 |
| 0290 | K: Ie>> 曲线跳闸时间乘数 | 100 - 10000 | 5 | 0.001 | F1 | 100 |
| 0291 | 复位时间类型: DMT / IDMT | 0 - 1 | 1 | - | F34 | 0 |
| 0292 | RTMS: Ie>> 复位时间乘数 | 25 - 3200 | 1 | 0.001 | F1 | 25 |

### 重合闸周期配置 (Recloser 79 Cycle Configuration)

| 地址 (hex) | 描述 | 值范围 | 步进 | 格式 | 默认值 |
|-----------|------|-------|------|------|-------|
| 0293 | I> 周期配置 | 0 - 2222 | 1 | F57 | 1111 |
| 0294 | I>> 周期配置 | 0 - 2222 | 1 | F57 | 1111 |
| 0295 | I>> 周期配置 | 0 - 2222 | 1 | F57 | 1111 |
| 0296 | Ie> 周期配置 | 0 - 2222 | 1 | F57 | 1111 |
| 0297 | Ie>> 周期配置 | 0 - 2222 | 1 | F57 | 1111 |
| 0298 | Ie>> 周期配置 | 0 - 2222 | 1 | F57 | 1111 |
| 0299 | Pe/IeCos> 周期配置 | 0 - 2222 | 1 | F57 | 1111 |
| 029A | Pe/IeCos>> 周期配置 | 0 - 2222 | 1 | F57 | 1111 |

### 有功功率保护 (Active Power)

**有功功率保护** 包括 P>、P<、P>>、P<< 四个方向性功率保护功能。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 02A0 | P> 运行模式 | 0-1 | 1 | - | F24 | 0 |
| 02A2 | 跳闸时间 tP> | 0-15000 | 1 | 10ms | F1 | 0 |
| 02A3 | P> 方向角 | 0-359 | 1 | Degree | F1 | 0 |
| 02A4 | P< 运行模式 | 0-1 | 1 | - | F24 | 0 |
| 02A6 | 跳闸时间 tP< | 0-15000 | 1 | 10ms | F1 | 0 |
| 02A7 | P< 方向角 | 0-359 | 1 | Degree | F1 | 0 |
| 02A8 | P>> 运行模式 | 0-1 | 1 | - | F24 | 0 |
| 02AA | 跳闸时间 tP>> | 0-15000 | 1 | 10mS | F1 | 0 |
| 02AB | P>> 方向角 | 0-359 | 1 | Degree | F1 | 0 |
| 02AC | P<< 运行模式 | 0-1 | 1 | - | F24 | 0 |
| 02AE | 跳闸时间 tP<< | 0-15000 | 1 | 10ms | F1 | 0 |
| 02AF | P<< 方向角 | 0-359 | 1 | Degree | F1 | 0 |

### 有功功率值配置表

| 参数 | 电压范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----|---------|-------|------|------|------|-------|
| P> 值 | 57-130V | 1-10000 | 1 | W.In | F1 | 10000 |
| P> 值 | 220-480V | 4-40000 | 1 | W.In | F1 | 40000 |
| P< 触发值 | 57-130V | 1-10000 | 1 | W x In | F1 | 1 |
| P< 触发值 | 220-480V | 4-40000 | 1 | W x In | F1 | 5 |
| P>> 值 | 57-130V | 1-10000 | 1 | W.In | F1 | 10000 |
| P>> 值 | 220-480V | 4-40000 | 1 | W.In | F1 | 40000 |
| P<< 触发值 | 57-130V | 1-10000 | 1 | W x In | F1 | 1 |
| P<< 触发值 | 220-480V | 4-40000 | 1 | W x In | F1 | 5 |

### 频率保护 (Frequency)

**频率保护** 提供 f1 至 f6 共六个频率阈值，支持 50Hz 和 60Hz 标称频率。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 02B0 | f1 运行模式 | 0-2 | 1 | - | F68 | 0 |
| 02B2 | 跳闸时间 tf1 | 0-60000 | 1 | 10ms | F1 | 0 |
| 02B3 | f2 运行模式 | 0-2 | 1 | - | F68 | 0 |
| 02B5 | 跳闸时间 tf2 | 0-60000 | 1 | 10ms | F1 | 0 |
| 02B6 | f3 运行模式 | 0-2 | 1 | - | F68 | 0 |
| 02B8 | 跳闸时间 tf3 | 0-60000 | 1 | 10ms | F1 | 0 |
| 02B9 | f4 运行模式 | 0-2 | 1 | - | F68 | 0 |
| 02BB | 跳闸时间 tf4 | 0-60000 | 1 | 10ms | F1 | 0 |
| 02BC | f5 运行模式 | 0-2 | 1 | - | F68 | 0 |
| 02BE | 跳闸时间 tf5 | 0-60000 | 1 | 10ms | F1 | 0 |
| 02BF | f6 运行模式 | 0-2 | 1 | - | F68 | 0 |
| 02C1 | 跳闸时间 tf6 | 0-60000 | 1 | 10ms | F1 | 0 |

### 频率值配置表

| 参数 | 标称频率 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----|---------|-------|------|------|------|-------|
| f1 值 | 50 Hz | 4510-5490 | 1 | 10mHz | F1 | 5000 |
| f1 值 | 60 Hz | 5510-6490 | 1 | 10mHz | F1 | 6000 |
| f2 值 | 50 Hz | 4510-5490 | 1 | 10mHz | F1 | 5000 |
| f2 值 | 60 Hz | 5510-6490 | 1 | 10mHz | F1 | 6000 |
| f3 值 | 50 Hz | 4510-5490 | 1 | 10mHz | F1 | 5000 |
| f3 值 | 60 Hz | 5510-6490 | 1 | 10mHz | F1 | 6000 |
| f4 值 | 50 Hz | 4510-5490 | 1 | 10mHz | F1 | 5000 |
| f4 值 | 60 Hz | 5510-6490 | 1 | 10mHz | F1 | 6000 |
| f5 值 | 50 Hz | 4510-5490 | 1 | 10mHz | F1 | 5000 |
| f5 值 | 60 Hz | 5510-6490 | 1 | 10mHz | F1 | 6000 |
| f6 值 | 50 Hz | 4510-5490 | 1 | 10mHz | F1 | 5000 |
| f6 值 | 60 Hz | 5510-6490 | 1 | 10mHz | F1 | 6000 |

### 欠电流保护 (Protection 37)

**欠电流保护** (ANSI 37) 支持通过 52A 或 U< 进行抑制。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 02C2 | 通过 52A 抑制 I< | 0-1 | 1 | - | F24 | 0 |
| 02C3 | 通过 U< 抑制 I< | 0-1 | 1 | - | F24 | 0 |

### U< 抑制 I< 值配置表

| 电压范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|---------|-------|------|------|------|-------|
| 57-130V | 20-1300 | 1 | 100mV | F1 | 50 |
| 220-480V | 100-4800 | 5 | 100mV | F1 | 200 |

### 无功功率保护 (Reactive Power)

**无功功率保护** 包括 Q>、Q<、Q>>、Q<< 四个方向性无功功率保护功能。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 02C5 | Q> 运行模式 | 0-1 | 1 | - | F24 | 0 |
| 02C7 | 跳闸时间 tQ> | 0-15000 | 1 | 10ms | F1 | 0 |
| 02C8 | Q> 方向角 | 0-359 | 1 | Degree | F1 | 0 |
| 02C9 | Q< 运行模式 | 0-1 | 1 | - | F24 | 0 |
| 02CB | 跳闸时间 tQ< | 0-15000 | 1 | 10ms | F1 | 0 |
| 02CC | Q< 方向角 | 0-359 | 1 | Degree | F1 | 0 |
| 02CD | Q>> 运行模式 | 0-1 | 1 | - | F24 | 0 |
| 02CF | 跳闸时间 tQ>> | 0-15000 | 1 | 10mS | F1 | 0 |
| 02D0 | Q>> 方向角 | 0-359 | 1 | Degree | F1 | 0 |
| 02D1 | Q<< 运行模式 | 0-1 | 1 | - | F24 | 0 |
| 02D3 | 跳闸时间 tQ<< | 0-15000 | 1 | 10ms | F1 | 0 |
| 02D4 | Q<< 方向角 | 0-359 | 1 | Degree | F1 | 0 |

### 无功功率值配置表

| 参数 | 电压范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----|---------|-------|------|------|------|-------|
| Q> 触发值 | 57-130V | 1-10000 | 1 | W x In | F1 | 10000 |
| Q> 触发值 | 220-480V | 4-40000 | 1 | W x In | F1 | 40000 |
| Q< 触发值 | 57-130V | 1-10000 | 1 | W x In | F1 | 1 |
| Q< 触发值 | 220-480V | 4-40000 | 1 | W x In | F1 | 5 |
| Q>> 触发值 | 57-130V | 1-10000 | 1 | W x In | F1 | 10000 |
| Q>> 触发值 | 220-480V | 4-40000 | 1 | W x In | F1 | 40000 |
| Q<< 触发值 | 57-130V | 1-10000 | 1 | W x In | F1 | 1 |
| Q<< 触发值 | 220-480V | 4-40000 | 1 | W x In | F1 | 5 |

### 重合闸附加参数 (Recloser 79 Additional)

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 02D5 | 跳闸次数/时间块？ | 0 - 1 | 1 | - | F24 | 0 |
| 02D6 | 开断次数 | 2-100 | 1 | - | F1 | 10 |
| 02D7 | 时间周期 | 10 - 1440 | 1 | minutes | F1 | 60 |

### 死区时间配置 (Dead Time)

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 02D8-02D9 | 死区时间 tl> | 5 - 60000 | 1 | 10 ms | F18A | 5 |
| 02DA-02DB | 死区时间 tl>> | 5 - 60000 | 1 | 10 ms | F18A | 5 |
| 02DC-02DD | 死区时间 tl>> | 5 - 60000 | 1 | 10 ms | F18A | 5 |
| 02DE-02DF | 死区时间 tIE> | 5 - 60000 | 1 | 10 ms | F18A | 5 |
| 02E0-02E1 | 死区时间 tIE>> | 5 - 60000 | 1 | 10 ms | F18A | 5 |
| 02E2-02E3 | 死区时间 tIE>> | 5 - 60000 | 1 | 10 ms | F18A | 5 |

### 方向性接地过电流保护 [50N/51N] Ie_d>

**方向性接地过电流保护** 提供 Ie_d> 参数配置，支持方向角设置。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 02E4 | Ie_d> 运行模式 | 0-1-2 | 1 | - | F24A | 0 |
| 02E5 | Ie_d> 阈值 | 10 to 4000 | 1 | 1/100 IEn | F1 | 100 |
| 02E6 | Ie_d> 跳闸时间类型 | - | - | - | F3 | 0 |
| 02E7 | DMT 跳闸时间 tl_d> | 0 to 15000 | 1 | 1/100 s | F1 | 0 |
| 02E8 | TMS: Ie_d> 跳闸时间乘数 | 25 to 1500 | 1 | 1/1000 | F1 | 25 |
| 02E9 | K: Ie_d> RI曲线跳闸时间乘数 | 100 to 10000 | 5 | 1/1000 | F1 | 100 |
| 02EA | Ie_d> 复位时间类型 DMT 或 IDMT | 0 - 1 | 1 | - | F34 | 0 |
| 02EB | DMT 复位时间 Ie_d> | 0 to 10000 | 1 | 1/100 s | F1 | 0 |
| 02EC | RTMS: Ie_d> 复位时间乘数 | 25 - 3200 | 1 | 0.001 | F1 | 25 |
| 02EE | 转矩 (RCA) 角 Ie_d>^Ue | 0 - 359 | 1 | Degree | F1 | 0 |
| 02EF | 跳闸角 Ie_d>^Ue | 10 - 170 | 1 | Degree | F1 | 10 |

### Ue>>> 值用于 Ie_d> 配置表

| 电压范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|---------|-------|------|------|------|-------|
| 57-130V | 10 - 2600 | 1 | 1/10 V | F1 | 1000 |
| 220-480V | 40 - 7200 | 5 | 1/10 V | F1 | 4000 |

### 欠电压保护 (Protection 27)

**欠电压保护** (ANSI 27) 支持通过 52a 进行抑制。

| 地址 (hex) | 描述 | 值范围 | 步进 | 格式 | 默认值 |
|-----------|------|-------|------|------|-------|
| 02F1 | U< 和 U<< 通过 52a 抑制 | 0 - 3 | 1 | F86 | 0 |

### 频率变化率保护 [81R] (Rate of Change of Frequency)

**频率变化率保护** (ANSI 81R) 提供 df/dt1 至 df/dt6 共六个阈值。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 02F2 | df/dt1 激活 | 0 - 1 | 1 | - | F24 | 0 |
| 02F3 | df/dt1 阈值 | -100 - +100 | 1 | 0.1Hz/s | F2 | +10 |
| 02F4 | df/dt2 激活 | 0 - 1 | 1 | - | F24 | 0 |
| 02F5 | df/dt2 阈值 | -100 - +100 | 1 | 0.1Hz/s | F2 | +10 |
| 02F6 | df/dt3 激活 | 0 - 1 | 1 | - | F24 | 0 |
| 02F7 | df/dt3 阈值 | -100 - +100 | 1 | 0.1Hz/s | F2 | +10 |
| 02F8 | df/dt4 激活 | 0 - 1 | 1 | - | F24 | 0 |
| 02F9 | df/dt4 阈值 | -100 - +100 | 1 | 0.1Hz/s | F2 | +10 |
| 02FA | df/dt5 激活 | 0 - 1 | 1 | - | F24 | 0 |
| 02FB | df/dt5 阈值 | -100 - +100 | 1 | 0.1Hz/s | F2 | +10 |
| 02FC | df/dt6 激活 | 0 - 1 | 1 | - | F24 | 0 |
| 02FD | df/dt6 阈值 | -100 - +100 | 1 | 0.1Hz/s | F2 | +10 |

---

## 3.3.2 页面 25H - 设置组 1 远程参数 (续)

### 方向性接地过电流保护 [50N/51N] Ie_d>>

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 2500 | Ie_d>> 运行模式 | 0-1-2 | 1 | - | F24A | 0 |
| 2501 | Ie_d>> 阈值 | 10 to 4000 | 1 | 1/100 IEn | F1 | 100 |
| 2502 | Ie_d>> 跳闸时间类型 | - | - | - | F3 | 0 |
| 2503 | DMT 跳闸时间 tIe_d>> | 0 to 15000 | 1 | 1/100 s | F1 | 0 |
| 2504 | TMS: Ie_d>> 跳闸时间乘数 | 25 to 1500 | 1 | 1/1000 | F1 | 25 |
| 2505 | K: Ie_d>> RI曲线跳闸时间乘数 | 100 to 10000 | 5 | 1/1000 | F1 | 100 |
| 2506 | Ie_d>> 复位时间类型 DMT 或 IDMT | 0 - 1 | 1 | - | F34 | 0 |
| 2507 | DMT 复位时间 Ie_d>> | 0 to 10000 | 1 | 1/100 s | F1 | 0 |
| 2508 | RTMS: Ie_d>> 复位时间乘数 | 25 - 3200 | 1 | 0.001 | F1 | 25 |
| 250A | 转矩 (RCA) 角 Ie_d>>^Ue | 0 - 359 | 1 | Degree | F1 | 0 |
| 250B | 跳闸角 Ie_d>>^Ue | 10 - 170 | 1 | Degree | F1 | 10 |

### Ue 值用于 Ie_d>> 配置表

| 电压范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|---------|-------|------|------|------|-------|
| 57-130V | 10 - 2600 | 1 | 1/10 V | F1 | 1000 |
| 220-480V | 40 - 7200 | 5 | 1/10 V | F1 | 4000 |

### 负序电压保护 [47] V2> / V2>>

**负序电压保护** (ANSI 47) 提供两级阈值 V2> 和 V2>>。

| 地址 (hex) | 描述 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----------|------|-------|------|------|------|-------|
| 250D | V2> 运行模式 | 0-1 | 1 | - | F24 | 0 |
| 250F | DMT 跳闸时间 V2> | 0 to 10000 | 1 | 1/100s | F1 | 500 |
| 2510 | V2>> 运行模式 | 0-1 | 1 | - | F24 | 0 |
| 2512 | DMT 跳闸时间 V2>> | 0 to 10000 | 1 | 1/100s | F1 | 500 |

### V2> / V2>> 阈值配置表

| 参数 | 电压范围 | 值范围 | 步进 | 单位 | 格式 | 默认值 |
|-----|---------|-------|------|------|------|-------|
| V2> 阈值 | 57-130V | 1-130V | 10 | 1/10V | F1 | 150 |
| V2> 阈值 | 220-480V | 4-480V | 40 | 1/10V | F1 | 600 |
| V2>> 阈值 | 57-130V | 1-130V | 10 | 1/10V | F1 | 150 |
| V2>> 阈值 | 220-480V | 4-480V | 40 | 1/10V | F1 | 600 |

---

## 3.3.3 页面 3H - 设置组 2 远程参数

地址 03XX（页面 03）等同于地址 26XX（页面 26）。

结构与组 1（页面 2H）相同：将地址 02XX 替换为 03XX。

---

## 3.3.4 页面 24H - 设置组 1 远程参数

页面 24XX：结构与组 1 相同，地址以 24XX（页面 24）开头，而非 02XX。

页面 25H：设置组 1 远程参数的延续（参考前表）。

---

## 3.3.5 页面 26H - 设置组 2 远程参数

页面 26XX：结构与组 1（页面 02H）相同，地址以 26XX 开头，而非 02XX。

页面 27H：设置组 2 远程参数的延续。

页面 27XX：结构与组 1（页面 25H）相同。将地址 25XX 替换为 27XX。

---

## 3.3.6 页面 28H - 设置组 3 远程参数

页面 28H：结构与组 1（页面 02H）相同。将地址 02XX 替换为 28XX。

页面 29H：设置组 3 远程参数的延续。

页面 29XX：结构与组 1（页面 25H）相同。将地址 25XX 替换为 29XX。

---

## 3.3.7 页面 2AH - 设置组 4 远程参数

页面 2AH：结构与组 1（页面 02H）相同。将地址 02XX 替换为 2AXX。

页面 2BH：设置组 4 远程参数的延续。

页面 2BXX：结构与组 1（页面 25H）相同。将地址 25XX 替换为 2BXX。

---

## 3.3.8 页面 2CH - 设置组 5 远程参数

页面 2CH：结构与组 1（页面 02H）相同。将地址 02XX 替换为 2CXX。

页面 2DH：设置组 5 远程参数的延续。

页面 2DXX：结构与组 1（页面 25H）相同。将地址 25XX 替换为 2DXX。

---

## 3.3.9 页面 2EH - 设置组 6 远程参数

页面 2EXX：结构与组 1（页面 02H）相同。将地址 02XX 替换为 2EXX。

页面 2FH：设置组 6 远程参数的延续。

页面 2FXX：结构与组 1（页面 25H）相同。将地址 25XX 替换为 2FXX。

---

## 3.3.10 页面 30H - 设置组 7 远程参数

页面 30H：结构与组 1（页面 02H）相同。将地址 02XX 替换为 30XX。

页面 31H：设置组 7 远程参数的延续。

页面 31XX：结构与组 1（页面 25H）相同。将地址 25XX 替换为 31XX。

---

## 3.3.11 页面 32H - 设置组 8 远程参数

页面 32H：结构与组 1（页面 02H）相同。将地址 02XX 替换为 32XX。

页面 33H：设置组 8 远程参数的延续。

页面 33XX：结构与组 1（页面 25H）相同。将地址 25XX 替换为 33XX。

---

## 3.4 布尔方程 (Boolean Equations)

### 3.4.1 页面 5H - 布尔方程参数

**布尔方程** 允许用户通过逻辑运算符和操作数自定义保护逻辑。系统支持方程 A、B、C 三组，每组包含 16 个方程（00-15）。

每个方程由 **运算符** 和 **操作数** 组成：
- 方程起始运算符 (F70)：0-1
- 中间运算符 (F71)：0-3
- 操作数 (F72)：0-111

| 地址 (hex) | 描述 | 值范围 | 步进 | 格式 | 默认值 |
|-----------|------|-------|------|------|-------|
| 0500 | 方程 A.00 运算符 | 0 - 1 | 1 | F70 | 0 |
| 0501 | 方程 A.00 操作数 | 0 - 111 | 1 | F72 | 0 |
| 0502 | 方程 A.01 运算符 | 0 - 3 | 1 | F71 | 0 |
| 0503 | 方程 A.01 操作数 | 0 - 111 | 1 | F72 | 0 |
| ... | ... | ... | ... | ... | ... |
| 051E | 方程 A.15 运算符 | 0 - 3 | 1 | F71 | 0 |
| 051F | 方程 A.15 操作数 | 0 - 111 | 1 | F72 | 0 |
| 0520 | 方程 B.00 运算符 | 0 - 1 | 1 | F70 | 0 |
| 0521 | 方程 B.00 操作数 | 0 - 111 | 1 | F72 | 0 |
| ... | ... | ... | ... | ... | ... |
| 053E | 方程 B.15 运算符 | 0 - 3 | 1 | F71 | 0 |
| 053F | 方程 B.15 操作数 | 0 - 111 | 1 | F72 | 0 |
| 0540 | 方程 C.00 运算符 | 0 - 1 | 1 | F70 | 0 |
| 0541 | 方程 C.00 操作数 | 0 - 111 | 1 | F72 | 0 |
| ... | ... | ... | ... | ... | ... |
| 0552 | 方程 C.09 运算符 | 0 - 3 | 1 | F71 | 0 |
| 0553 | 方程 C.09 操作数 | 0 - 111 | 1 | F72 | 0 |

### 布尔方程结构说明

每个方程由以下部分组成：
- **运算符**：定义逻辑操作（AND、OR、NOT 等）
  - F70 (起始运算符)：0-1
  - F71 (中间运算符)：0-3
- **操作数**：指向具体的保护功能或逻辑信号（0-111）

方程 A 和 B 各包含 16 个方程（00-15），方程 C 包含 10 个方程（00-09）。

# 3.4 Boolean Equations

## 操作数地址映射（C.09 至 H.15）

本设备为布尔方程（Boolean equations）分配了专用的操作数（operand）和运算符（operator）地址空间。每个方程由两部分组成：**运算符**（operator）和**操作数**（operand），分别存储在不同的地址中。

### 地址分配规则

| 地址范围（十六进制） | 内容 | 值范围 | 步长 | 格式 | 默认值 |
|-------------------|------|--------|------|------|--------|
| 0550-055F | Equation C.09 至 C.15 操作数 | 0-3 / 0-111 | 1 | F71 / F72 | 0 |
| 0560-057F | Equation D.00 至 D.15 操作数/运算符 | 0-1 / 0-3 / 0-111 | 1 | F70 / F71 / F72 | 0 |
| 0580-059F | Equation E.00 至 E.15 操作数/运算符 | 0-1 / 0-3 / 0-111 | 1 | F70 / F71 / F72 | 0 |
| 05A0-05BF | Equation F.00 至 F.15 操作数/运算符 | 0-1 / 0-3 / 0-111 | 1 | F70 / F71 / F72 | 0 |
| 05C0-05DF | Equation G.00 至 G.15 操作数/运算符 | 0-1 / 0-3 / 0-111 | 1 | F70 / F71 / F72 | 0 |
| 05E0-05FF | Equation H.00 至 H.15 操作数/运算符 | 0-1 / 0-3 / 0-111 | 1 | F70 / F71 / F72 | 0 |

### 格式说明

- **F70**：运算符，值范围 0-1（1 字节）
- **F71**：操作数，值范围 0-3（1 字节）
- **F72**：操作数，值范围 0-111（1 字节）

每个方程组的第一个地址（如 0560、0580、05A0 等）为运算符，后续地址为操作数。运算符和操作数共同定义了一个布尔方程的逻辑行为。

---

# 3.5 Remote Controls, Device Status & Time Synchronisation

## 3.5.1 Page 4H - Remote Controls

远程控制寄存器用于通过通信接口执行远程操作命令。

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 格式 | 默认值 |
|----------------|------|------|--------|------|------|--------|
| 0400 | Remote control | Remote control word 1 | 0-65535 | 1 | F9 | 0 |
| 0401 | | Calibration mode | | | | 0 |
| 0402 | | Remote control word 2 (single output command) | 0-511 | 1 | F39 | 0 |
| 0403 | | Remote control word 3 | 0-65535 | 1 | F9A | 0 |
| 0404 | | Remote control word 4 | 0-65535 | 1 | F9B | 0 |
| 0405 | | Keyboard remote control | Binary | 1 | F81 | 0 |

## 3.5.2 Page 7H - Device Status

设备状态寄存器用于读取继电器状态。

| 地址（十六进制） | 组 | 描述 | 值范围 | 步长 | 单位 | 格式 | 默认值 |
|----------------|------|------|--------|------|------|------|--------|
| 0700 | | Relays status | | 1 | - | F23 | 0 |

## 3.5.3 Page 8H - Time Synchronisation

时间同步功能仅支持写入或读取 4 个字（功能码 16 或 3）。时间同步格式基于 8 字节（4 个字）。格式（F52）取决于地址 012Fh 的设置。

### 私有日期格式

| 时间字段 | 地址（十六进制） | 字节数 | 掩码（十六进制） | 值范围 | 单位 |
|---------|----------------|--------|----------------|--------|------|
| Year | 0800 | 2 | FFFF | 1994-2093 | Years |
| Month | 0801 | 1 (Hi) | FF | 1-12 | Months |
| Day | 0801 | 1 (Lo) | FF | 1-31 | Days |
| Hour | 0802 | 1 (Hi) | FF | 0-23 | Hours |
| Minute | 0802 | 1 (Lo) | FF | 0-59 | Minutes |
| Milliseconds | 0803 | 2 | FFFF | 0-59999 | ms |

### IEC 60870-5-103 格式

| 时间字段 | 地址（十六进制） | 字节数 | 掩码（十六进制） | 值范围 | 单位 |
|---------|----------------|--------|----------------|--------|------|
| Year | 0800 | 1 (Hi) + 1 (Lo) | 7F | 94-99 (1994-1999), 0-93 (2000-2093) | Years |
| Month | 0801 | 1 (Hi) | 0F | 1-12 | Months |
| Day of the week | 0801 | 1 (Lo) | E0 | 1-7 (Monday-Sunday) | Days |
| Day of the month | 0801 | 1 (Lo) | 1F | 1-31 | Days |
| Season | 0802 | 1 (Hi) | 80 | 0-1 (summer-winter) | |
| Hour | 0802 | 1 (Hi) | 1F | 0-23 | Hours |
| Date validity | 0802 | 1 (Lo) | 80 | 0-1 (valid-invalid) | |
| Minute | 0802 | 1 (Lo) | 3F | 0-59 | Minutes |
| Milliseconds | 0803 | 2 | FFFF | 0-59999 | ms |

---

# 3.6 Disturbance Records

扰动记录（[[Disturbance Records]]）功能用于记录电力系统故障时的波形数据。系统包含 25 页数据页（9h 至 21h）和若干配置页（38h 至 3Ch）。

## 3.6.1 Pages 9H to 21H - Disturbance Record Data

扰动记录数据占用 25 页，每页包含 250 个字。数据页包含来自单个记录的单个通道的采样值。

| 地址范围（十六进制） | 内容 |
|-------------------|------|
| 0900h 至 09FAh | 250 个扰动数据字 |
| 0A00h 至 0AFAh | 250 个扰动数据字 |
| 0B00h 至 0BFAh | 250 个扰动数据字 |
| 0C00h 至 0CFAh | 250 个扰动数据字 |
| 0D00h 至 0DFAh | 250 个扰动数据字 |
| 0E00h 至 0EFA h | 250 个扰动数据字 |
| 0F00h 至 0FFAh | 250 个扰动数据字 |
| 1000h 至 10FAh | 250 个扰动数据字 |
| 1100h 至 11FAh | 250 个扰动数据字 |
| 1200h 至 12FAh | 250 个扰动数据字 |
| 1300h 至 13FAh | 250 个扰动数据字 |
| 1400h 至 14FAh | 250 个扰动数据字 |
| 1500h 至 15FAh | 250 个扰动数据字 |
| 1600h 至 16FAh | 250 个扰动数据字 |
| 1700h 至 17FAh | 250 个扰动数据字 |
| 1800h 至 18FAh | 250 个扰动数据字 |
| 1900h 至 19FAh | 250 个扰动数据字 |
| 1A00h 至 1AFAh | 250 个扰动数据字 |
| 1B00h 至 1BFAh | 250 个扰动数据字 |
| 1C00h 至 1CFAh | 250 个扰动数据字 |
| 1D00h 至 1DFAh | 250 个扰动数据字 |
| 1E00h 至 1EFAh | 250 个扰动数据字 |
| 1F00h 至 1FFAh | 250 个扰动数据字 |
| 2000h 至 20FAh | 250 个扰动数据字 |
| 2100h 至 21FAh | 250 个扰动数据字 |

## 3.6.1.1 Meaning of Each Channel Value

每个通道的值含义及换算公式如下：

### 电流通道（IA, IB, IC, Ie）

电流值为有符号 16 位字，等效于 ADC 值。

**相电流值计算公式：**
```
Line phase current value (primary) = value × phase primary CT ratio × √2 / 800
```

**接地电流值计算公式（取决于标称接地电流范围）：**

| 标称接地电流范围 | 计算公式 |
|----------------|----------|
| 0.1 至 40 Ien | Line earth current (primary) = value × earth primary CT ratio × √2 / 800 |
| 0.01 至 8 Ien | Line earth current (primary) = value × earth primary CT ratio × √2 / 3277 |
| 0.002 至 1 Ien | Line earth current (primary) = value × earth primary CT ratio × √2 / 32700 |

### 电压通道（UA, UB, UC/Ue）

电压值为有符号 16 位字，等效于 ADC 值。

**相电压值计算公式（取决于标称相电压范围）：**

| 标称相电压范围 | 计算公式 |
|--------------|----------|
| 57 至 130 V | Line phase voltage (primary) = value × (phase primary VT ratio / phase secondary VT ratio) × √2 / 126 |
| 220 至 480 V | Line phase voltage (primary) = value × √2 / 34 |

**接地电压值计算公式（取决于标称接地电压范围）：**

| 标称接地电压范围 | 计算公式 |
|----------------|----------|
| 57 至 130 V | Line earth voltage (primary) = value × (earth primary VT ratio / earth secondary VT ratio) × √2 / 126 |
| 220 至 480 V | Line earth voltage (primary) = value × √2 / 34 |

### 频率通道

频率通道值为两个采样点之间的时间间隔，单位为微秒。

### 逻辑通道

逻辑通道用于传输继电器状态和逻辑输入状态，根据通信协议不同而有所区别。

#### 逻辑通道 1（MODBUS 或 DNP3 后端口）

| 位 | 内容 |
|----|------|
| Bit 0 | Trip relay (RL1) |
| Bit 1 | Output relay 2 (RL2) |
| Bit 2 | Output relay 3 (RL3) |
| Bit 3 | Output relay 4 (RL4) |
| Bit 4 | Watch-Dog relay (RL0) |
| Bit 5 | Output relay 5 (RL5) |
| Bit 6 | Output relay 6 (RL6) |
| Bit 7 | Output relay 7 (RL7) |
| Bit 8 | Output relay 8 (RL8) |
| Bit 9 | Logical input 1 (EL1) |
| Bit 10 | Logical input 2 (EL2) |
| Bit 11 | Logical input 3 (EL3) |
| Bit 12 | Logical input 4 (EL4) |
| Bit 13 | Logical input 5 (EL5) |
| Bit 14 | Logical input 6 (EL6) |
| Bit 15 | Logical input 7 (EL7) |

#### 逻辑通道 2（MODBUS 或 DNP3 后端口）

| 位 | 内容 |
|----|------|
| Bit 0 | Logical input 8 (EL8) |
| Bit 1 | Logical input 9 (EL9) |
| Bit 2 | Logical input 10 (EL10) |
| Bit 3 | Logical input 11 (EL11) |
| Bit 4 | Logical input 12 (EL12) |
| Bit 5-15 | Reserved (EL13-EL16) |

#### 逻辑通道 1（IEC 60870-5-103 后端口）

| 位 | 内容 |
|----|------|
| Bit 0 | General Start |
| Bit 1 | CB Failure |
| Bit 2 | General Trip |
| Bit 3 | trip tl> |
| Bit 4 | trip tl>> or trip tl>>> |
| Bit 5 | trip tle> |
| Bit 6 | trip tle>> or trip tle>>> or trip tle_d> or trip tle_d>> |
| Bit 7 | trip tPw> |
| Bit 8 | trip tPw>> |
| Bit 9-15 | Logical input 1-7 (EL1-EL7) |

#### 逻辑通道 2（IEC 60870-5-103 后端口）

| 位 | 内容 |
|----|------|
| Bit 0-4 | Logical input 8-12 (EL8-EL12) |
| Bit 5-6 | Reserved (EL13-EL14) |
| Bit 7 | Trip relay (RL1) |
| Bit 8 | Output relay 2 (RL2) |
| Bit 9 | Output relay 3 (RL3) |
| Bit 10 | Output relay 4 (RL4) |
| Bit 11 | Watch-Dog relay (RL0) |
| Bit 12 | Output relay 5 (RL5) |
| Bit 13 | Output relay 6 (RL6) |
| Bit 14 | Output relay 7 (RL7) |
| Bit 15 | Output relay 8 (RL8) |

## 3.6.2 Page 22H - Disturbance Record Index Frame

扰动记录索引帧用于读取单个扰动记录的元数据。

| 地址（十六进制） | 内容 |
|----------------|------|
| 2200h | Disturbance data index frame |

**索引帧字定义：**

| 字序号 | 内容 |
|-------|------|
| 1 | Disturbance record number |
| 2-3 | Disturbance record finish date (second) |
| 4-5 | Disturbance record finish date (millisecond) |
| 6 | Disturbance record starting condition: 1=tripping command (RL1), 2=instantaneous, 3=remote command, 4=logical input |
| 7 | Frequency at the post-time beginning |

## 3.6.3 Pages 38H to 3CH - Disturbance Record & Channel Selection

扰动记录和通道选择页面用于选择要上传的扰动记录和通道。每个地址读取返回 19 个字。

**通道选择映射：**

| 地址（十六进制） | 扰动记录号 | 通道 |
|----------------|-----------|------|
| 3800h-3809h | 1 | IA, IB, IC, Ie, UA, UB, UC/Ue, Frequency, Logical infos 1, Logical infos 2 |
| 3900h-3909h | 2 | IA, IB, IC, Ie, UA, UB, UC/Ue, Frequency, Logical infos 1, Logical infos 2 |
| 3A00h-3A09h | 3 | IA, IB, IC, Ie, UA, UB, UC/Ue, Frequency, Logical infos 1, Logical infos 2 |
| 3B00h-3B09h | 4 | IA, IB, IC, Ie, UA, UB, UC/Ue, Frequency, Logical infos 1, Logical infos 2 |
| 3C00h-3C09h | 5 | IA, IB, IC, Ie, UA, UB, UC/Ue, Frequency, Logical infos 1, Logical infos 2 |

**返回的 19 个字定义：**

| 字序号 | 内容 |
|-------|------|
| 1 | Number of samples included in the mapping |
| 2 | Sample number in pre-time |
| 3 | Sample number in post-time |
| 4 | Phase primary CT |
| 5 | Phase secondary CT |
| 6 | Earth primary CT |
| 7 | Earth secondary CT |
| 8 | Phase Internal CT ratio |
| 9 | Earth Internal CT ratio |
| 10-11 | Phase primary VT (byte low, byte high) |
| 12 | Phase secondary VT |
| 13-14 | Earth primary VT (byte low, byte high) |
| 15 | Earth secondary VT |
| 16 | Internal VT ratio – numerator: 100 |
| 17 | Internal VT ratio – denominator: 12600 or 3400 |
| 18 | Last mapping page |
| 19 | Last mapping page words number |

### 相电流值计算公式（基于采样值）

```
Line phase current value (primary) = phase sampled value × phase primary CT × (1 / internal phase ratio) × √2
```

### 接地电流值计算公式（基于采样值）

```
Line earth current value (primary) = earth sampled value × earth primary CT ratio × (1 / internal earth ratio) × √2
```

### 相电压值计算公式（基于采样值）

```
Line phase voltage value (primary) = 100 × phase sampled value × (phase primary VT / phase secondary VT) × (100 / internal VT denominator) × √2
```

**参数说明：**
- phase primary VT 以 10V 为单位表示：phase primary VT = 4 表示 40V
- phase secondary VT 以 0.1V 为单位表示：phase secondary VT = 4 表示 0.4V
- phase internal VT denominator = 12600（A 范围），3400（B 范围）

**简化公式（取决于标称相电压范围）：**

| 标称相电压范围 | 计算公式 |
|--------------|----------|
| 57 至 130 V | Line phase voltage (primary) = value × (phase primary VT ratio / phase secondary VT ratio) / 63 |
| 220 至 480 V | Line phase voltage (primary) = value / 17 |

### 接地电压值计算公式（基于采样值）

```
Line earth voltage value (primary) = earth sampled value × earth primary VT ratio / earth internal VT ratio × √2
```

**参数说明：**
- earth primary VT 以 10V 为单位表示：earth primary VT = 4 表示 40V
- earth secondary VT 以 0.1V 为单位表示：earth secondary VT = 4 表示 0.4V
- earth internal VT denominator = 12600（A 范围），3400（B 范围）

**简化公式（取决于标称接地电压范围）：**

| 标称接地电压范围 | 计算公式 |
|----------------|----------|
| 57 至 130 V | Line earth voltage (primary) = value × (earth primary VT ratio / earth secondary VT ratio) / 63 |
| 220 至 480 V | Line earth voltage (primary) = value / 17 |

## 3.6.4 Page 3DH - Number of Disturbance Records Available

该页面用于读取可用的扰动记录数量。

| 地址（十六进制） | 内容 |
|----------------|------|
| 3D00h | Number of disturbance records available |

**返回字定义：**

| 字序号 | 内容 |
|-------|------|
| 1 | Number of disturbance records available |
| 2 | Oldest disturbance record number (n) |
| 3-6 | Date (取决于地址 012Fh 的格式 F52) |
| 7 | Disturbance record starting origin: 1=trip relay (RL1), 2=instantaneous threshold, 3=remote command, 4=logical input |
| 8 | Acknowledgement |
| 9 | Disturbance record previous number (n+1) |
| 10-13 | Date (取决于地址 012Fh 的格式 F52) |
| 14 | Disturbance record starting origin |
| 15 | Acknowledgement |
| 16 | Disturbance record previous number (n+2) |
| 17-20 | Date (取决于地址 012Fh 的格式 F52) |
| 21 | Disturbance record starting origin |
| 22 | Acknowledgement |
| 23 | Disturbance record previous number (n+3) |
| 24-27 | Date (取决于地址 012Fh 的格式 F52) |
| 28 | Disturbance record starting origin |
| 29 | Acknowledgement |
| 30 | Disturbance record previous number (n+4) |
| 31-36 | Date (取决于地址 012Fh 的格式 F52) |
| 35 | Disturbance record starting origin |
| 36 | Acknowledgement |

---

# 3.7 Events Records

事件记录（[[Events Records]]）功能用于记录设备运行过程中的重要事件。系统支持两种上传请求：Page 35h（无确认上传）和 Page 36h（上传最旧的未确认事件）。

## 事件确认模式

事件确认模式由远程控制字（地址 0400h）的位 12 决定：
- **位 12 = 0**：自动确认模式，读取事件即自动确认
- **位 12 = 1**：手动确认模式，需写入特定命令（设置地址 0400h 的位 13）来确认最旧事件

## 3.7.1 Page 35H - Event Record Data

事件记录数据占用 9 个字，地址范围为 3500h 至 35F9h（75 个事件）。

**事件记录字定义：**

| 字序号 | 内容 |
|-------|------|
| 1 | Event meaning (see table below) |
| 2 | MODBUS address |
| 3 | MODBUS associated value |
| 4 | Reserved |
| 5-8 | Date (取决于地址 012Fh 的格式 F52) |
| 9 | Acknowledgement: 0=non acknowledged, 1=acknowledged |

### 事件代码与含义

| 代码（十进制） | 事件含义 | 格式 | MODBUS 地址（十六进制） | 报警 |
|--------------|---------|------|----------------------|------|
| 01 | Control close (Remote, input, HMI) | F9 | 013 | |
| 02 | Control trip (Remote, input, HMI) | F9 | 013 | |
| 03 | Disturbance recording start | F73 | | |
| 04 | Trip output unlatch | F9 | 013 | |
| 05 | Settings change | Address | | |
| 06 | Remote thermal reset | F9 | | |
| 07 | Maintenance Mode | F9↑↓ | 0402 | Auto |
| 08 | Control relay in maintenance mode | F39↑↓ | 013 | |
| 09 | U< | F17↑↓ | 70 | Inhib & Self |
| 10 | U<< | F17↑↓ | 71 | Inhib & Self |
| 11 | Pe/Iecos> | F16↑↓ | 72 | Yes & Self |
| 12 | Pe/Iecos>> | F16↑↓ | 73 | Yes & Self |
| 13 | I< | F17↑↓ | 21 | Yes & Self |
| 14 | I2> | F17↑↓ | 7C | Yes & Self |
| 15 | I2>> | F17↑↓ | 7D | Yes & Self |
| 16 | I2>>> | F17↑↓ | 7E | Yes & Self |
| 17 | θ alarm (Thermal overload) | F37↑↓ | 020 | Yes |
| 18 | U> | F17↑↓ | 76 | Yes & Self |
| 19 | U>> | F17↑↓ | 77 | Yes & Self |
| 20 | Ue>>> | F16↑↓ | 7A | Yes & Self |
| 21 | I> | F17↑↓ | 14 | Yes & Self |
| 22 | I>> | F17↑↓ | 15 | Yes & Self |
| 23 | I>>> | F17↑↓ | 16 | Yes & Self |
| 24 | Ie> | F16↑↓ | 17 | Yes & Self |
| 25 | Ie>> | F16↑↓ | 18 | Yes & Self |
| 26 | Ie>>> | F16↑↓ | 19 | Yes & Self |
| 27 | U< trip | F17↑↓ | 70 | Inhib |
| 28 | U<< trip | F17↑↓ | 71 | Inhib |
| 29 | Pe/Iecos> trip | F16↑↓ | 72 | Yes |
| 30 | Pe/Iecos>> trip | F16↑↓ | 73 | Yes |
| 31 | I< trip | F17↑↓ | 21 | Yes |
| 32 | I2> trip | F17↑↓ | 7C | Yes |
| 33 | I2>> trip | F17↑↓ | 7D | Yes |
| 34 | I2>>> trip | F17↑↓ | 7E | Yes |
| 35 | θ trip (Thermal overload) | F37↑↓ | 20 | Yes |
| 36 | U> trip | F17↑↓ | 76 | Yes |
| 37 | U>> trip | F17↑↓ | 77 | Yes |
| 38 | Ue>>> trip | F16↑↓ | 7A | Yes |
| 39-41 | Reserved | | | |
| 42 | I> trip | F17↑↓ | 14 | Yes |
| 43 | I>> trip | F17↑↓ | 15 | Yes |
| 44 | I>>> trip | F17↑↓ | 16 | Yes |
| 45 | Ie> trip | F16↑↓ | 17 | Yes |
| 46 | Ie>> trip | F16↑↓ | 18 | Yes |
| 47 | Ie>>> trip | F16↑↓ | 19 | Yes |
| 48 | Trip SOTF | F38↑↓ | 23 | Yes |
| 49 | X1 trip: t AUX3 | F13 | 13 | |
| 50 | X1 trip: t AUX4 | F13 | 13 | |
| 51 | Equ. Log. A trip | F48↑↓ | 7F | Inhib |
| 52 | Equ. Log. B trip | F48↑↓ | 7F | Inhib |
| 53 | Equ. Log. C trip | F48↑↓ | 7F | Inhib |
| 54 | Equ. Log. D trip | F48↑↓ | 7F | Inhib |
| 55 | Broken conductor | F38↑↓ | 23 | Yes |
| 56 | t AUX1 trip | F38↑↓ | 23 | Inhib |
| 57 | t AUX2 trip | F38↑↓ | 23 | Inhib |
| 58 | CB Flt or SF6 low (by logical input) | F20↑↓ | 11 | Auto |
| 59 | Working | | | |

# 事件记录与故障记录数据映射

## 3.7.1 事件记录数据（Page 35H）

事件记录数据表定义了从地址 3500h 开始的 Modbus 寄存器映射，每个事件条目包含序号、数据项、格式类型、字节数和报警属性。

### 事件记录条目（序号 59-114）

| 序号 | 数据项 | 格式 | 字节数 | 报警属性 |
|------|--------|------|--------|----------|
| 59 | Working time | F43↑↓ | 28 | Yes |
| 60 | Operation numbers | F43↑↓ | 28 | Yes |
| 61 | Sum of switched square amps | F43↑↓ | 28 | Yes |
| 62 | Trip circuit supervision | F43↑↓ | 28 | Yes |
| 63 | Closing time | F43↑↓ | 28 | Yes |
| 64 | Reclose successful | F43↑↓ | 28 | Auto |
| 65 | Recloser final trip | F43↑↓ | 28 | |
| 66 | Recloser settings error | F43↑↓ | 28 | Auto |
| 67 | Circuit Breaker Failure | F38↑↓ | 23 | Yes |
| 68 | Selective scheme logic 1 (by logical input) | F20↑↓ | 11 | |
| 69 | Selective scheme logic 2 (by logical input) | F20↑↓ | 11 | |
| 70 | Blocking logic 1 (by logical input) | F20↑↓ | 11 | |
| 71 | Blocking logic 2 (by logical input) | F20↑↓ | 11 | |
| 72 | Setting group change | F55 | 11 | |
| 73 | O/O (by logical input) | F20↑↓ | 11 | |
| 74 | F/O (by logical input) | F20↑↓ | 11 | |
| 75 | All alarms acknowledgement (by logical input) | F20↑↓ | 11 | |
| 76 | Cold load pick up | F20↑↓ | 11 | |
| 77 | Input logic state change | F12↑↓ | 10 | |
| 78-102 | X1 trip 系列（θ trip, t l>, t l>>, t l>>>, t le>, t le>>, t Pe/lecos>, t Pe/lecos>>, t U<, t U<<, t I<, t U>, t U>>, t I2>, t I2>>, t I2>>>, t Ue>>>, Broken Conductor, Equ. Log. A-D, t AUX1, t AUX2） | F13 | 13 | |
| 103 | Output relays command | F39↑↓ | 402 | |
| 104 | Front panel single alarm acknowledge | | | |
| 105 | All alarms front panel acknowledgement | | | |
| 106 | Single alarm remote acknowledgement | | | |
| 107 | All alarms remote acknowledgement | | | |
| 108 | Major material alarm | F45↑↓ | 0F | Yes |
| 109 | Minor material alarm | F45↑↓ | 0F | Yes |
| 110 | Operating Latched Relays status | F27↑↓ | 2E | Auto |
| 111 | General "Start" protection (IEC 60870-5-103 protocol) | F95↑↓ | 0B | |
| 112 | Recloser in "Service" (IEC 60870-5-103 only) | F43↑↓ | 28 | |
| 113 | 52a by recloser (IEC 60870-5-103 protocol) | Cycle | | |
| 114 | Local parameter setting (password active) - (IEC 60870-5-103 protocol) | ↑↓ | | |

### 事件记录条目（序号 115-251）

| 序号 | 数据项 | 格式 | 字节数 | 报警属性 |
|------|--------|------|--------|----------|
| 115 | Start timer Breaker failure (by logical input) | F20A↑↓ | 0D | |
| 116 | t AUX3 trip | F38↑↓ | 23 | Inhib |
| 117 | t AUX4 trip | F38↑↓ | 23 | Inhib |
| 118 | Manual Close (by logical input) | F20A↑↓ | 0D | |
| 119 | X1 trip: SOTF | F38↑↓ | 23 | |
| 120 | Local Mode (by logical input) | F20A↑↓ | 0D | |
| 121-122 | I>> blocked | F38A↑↓ | 22 | |
| 123 | VTS | F38A↑↓ | 22 | Auto |
| 124 | V2> | F38A↑↓ | 22 | |
| 125 | V2>> | F38A↑↓ | 22 | |
| 126 | Recloser int locked | F43↑↓ | 28 | Auto |
| 127 | Recloser in progress | F43↑↓ | 28 | |
| 128 | Synchronization | F23 | | |
| 129 | Inrush blocking | F38A↑↓ | 22 | |
| 130 | P> | F38A↑↓ | 22 | Yes & Self |
| 131 | P>> | F38A↑↓ | 22 | Yes & Self |
| 132 | P> trip | F38A↑↓ | 22 | Yes |
| 133 | P>> trip | F38A↑↓ | 22 | Yes |
| 134-135 | X1 trip: t P>, t P>> | F13 | 13 | |
| 136-141 | f1-f6 | F67↑↓ | B5-BA | Yes & Self |
| 142-147 | tf1-tf6 | F67↑↓ | B5-BA | Yes |
| 148 | F out | F69↑↓ | BB | Auto |
| 149-154 | X1 trip: tf1-tf6 Trip | F13 | 13 | |
| 155-158 | Equ. Log. E-H trip | F48↑↓ | 7F | Inhib |
| 159-162 | X1 trip: Equ. Log. E-H | F13 | 13 | |
| 163 | Comm. IEC-103: Signals&Measurements blocking | F78 | 0668 | |
| 164 | Comm. IEC-103: Commands blocking | F78 | 0668 | |
| 165-172 | t AUX5-t AUX C trip | F38B↑↓ | 2F | Inhib |
| 173-180 | X1 trip: t AUX5-t AUXC | F13 | 13 | |
| 181 | Start Earth (for IEC-103) | | | |
| 182 | le_d> | F16↑↓ | 1A | Yes & Self |
| 183 | le_d> trip | F16↑↓ | 1A | Yes |
| 184 | X1 trip: t le_d | F13 | 13 | |
| 185 | Reset LEDs (by logical input) | F20B↑↓ | BE | |
| 186 | CTS | F38A↑↓ | 24 | Auto |
| 187-192 | df/dt1-df/dt6 | F94↑↓ | BF | Yes |
| 193-198 | X1 trip: df/dt1-df/dt6 Trip | F13 | 13 | |
| 199 | Recloser ext locked | F43↑↓ | 28 | Auto |
| 200-201 | P< | F38A↑↓ | 22 | Yes & Self |
| 202-203 | P< trip | F38A↑↓ | 22 | Yes |
| 204-205 | X1 trip: t P< | F13 | 13 | |
| 206-207 | Q>, Q>> | F38B↑↓ | 2F | Yes & Self |
| 208-209 | Q> trip, Q>> trip | F38B↑↓ | 2F | Yes |
| 210-211 | X1 trip: t Q>, t Q>> | F13 | 13 | |
| 212-213 | Q< | F38B↑↓ | 2F | Yes & Self |
| 214-215 | Q< trip | F38B↑↓ | 2F | Yes |
| 216-217 | X1 trip: t Q< | F13 | 13 | |
| 218-221 | Comm order 1-4 | F9A | 0403 | |
| 222 | "General Trip" (IEC 60870-5-103 protocol) | F95↑↓ | 0B | |
| 223-225 | Trip Phase A/B/C (IEC 60870-5-103 protocol) | F17↑↓ | 14/15/16 or 76/77 or 70/71 | |
| 226 | General reset command | F9A | 0403 | |
| 227-233 | Hardware alarm with power supplies (main, -3.3v, 5.0v, 3.3v, 12v, 1.3v, 0v) | F2 unit millivolt | 0x000F/0x00C2 | No |
| 234-242 | Hardware alarm with transformer 1-9 (offset excess) | F2 unit CAN | 0x00C3 | No |
| 243 | le_d>> | F16↑↓ | C4 | Yes & Self |
| 244 | le_d>> trip | F16↑↓ | C4 | Yes |
| 245 | X1 trip: t le_d>> | F13 | 13 | |
| 246 | V2> | F16↑↓ | C8 | Yes & Self |
| 247 | V2> trip | F16↑↓ | C8 | Yes |
| 248 | X1 V2> | F13 | 13 | |
| 249 | V2>> | F16↑↓ | C9 | Yes & Self |
| 250 | V2>> trip | F16↑↓ | C9 | Yes |
| 251 | X1 V2>> | F13 | 13 | |

### 事件记录属性说明

双箭头符号 ↑↓ 表示事件在事件发生（↑）和事件消失（↓）时均生成。事件发生时，对应格式的相应位设置为「1」；事件消失时，对应位设置为「0」。

**报警属性定义：**
- **Yes** = 报警需手动确认（前面板或通信）
- **Self** = 自复位启动保护报警（如果跳闸发生，设置地址 014Eh）
- **Inhib** = 报警可通过设置抑制（地址 0600h 和 0602h）
- **Auto** = 事件消失时报警自动确认

## 3.7.2 最旧事件数据（Page 36H）

最旧事件数据通过字读取访问（功能码 03）。

| 地址（十六进制） | 内容 |
|-----------------|------|
| 3600h | 最旧事件数据 |

## 3.8 故障记录

故障记录用于上传故障数据，使用以下地址：
- **3700h**: FAULT 1
- **3701h**: FAULT 2
- **3718h**: FAULT 25
- **3E00h**: 请求上传未确认的最旧存储故障记录

### 确认模式

确认模式取决于远程控制字（地址 400h）的位 12 状态：
- **位 12 置位**：手动确认
- **位 12 清零**：自动确认

自动模式下，读取故障即自动确认事件。手动模式下，需写入特定命令（设置地址 400h 控制字的位 14）来确认最旧故障。

### 3.8.1 故障记录值（Page 37H）

故障记录值通过字读取访问（功能码 03）。

| 地址（十六进制） | 内容 |
|-----------------|------|
| 3700h | 故障值记录 n°1 |
| 3701h | 故障值记录 n°2 |
| 3702h | 故障值记录 n°3 |
| - | ... |
| 3718h | 故障值记录 n°25 |

每个记录由 24 个字组成：

| 字序号 | 内容 |
|--------|------|
| 1 | 故障编号 |
| 2-5 | 事件日期（取决于地址 012Fh 格式 F52） |
| 6 | 故障季节（0=冬季，1=夏季，2=未定义） |
| 7 | 故障期间活动设置组（F55） |
| 8 | 相位起源（F90） |
| 9 | 故障记录起始起源（格式 F61） |
| 10-11 | 故障值（10: LS 字；11: MS 字）(1) |
| 12 | A 相电流值（标称值） |
| 13 | B 相电流值（标称值） |
| 14 | C 相电流值（标称值） |
| 15 | 接地电流值（标称值） |
| 16 | A 相电压值（标称值） |
| 17 | B 相电压值（标称值） |
| 18 | C 相电压值（标称值） |
| 19 | 接地电压值（标称值） |
| 20 | A 相电流与 B-C 相电压之间的角度 |
| 21 | B 相电流与 C-A 相电压之间的角度 |
| 22 | C 相电流与 A-B 相电压之间的角度 |
| 23 | 接地电流与接地电压之间的角度 |
| 24 | 确认状态（0=未确认，1=已确认） |

(1) 故障值为 CAN 值，需根据以下公式处理以找到对应的一次值。

### 故障值计算公式

#### 相电流值计算公式

**线路相电流值（一次值）= 值 × 相一次 CT 变比 / 800**

#### 接地电流值计算公式

公式取决于标称接地电流范围：

| 标称接地电流范围 | 计算公式 |
|------------------|----------|
| 0.1 至 40 Ien | 线路接地电流值（一次值）= 值 × 接地一次 CT 变比 / 800 |
| 0.01 至 8 Ien | 线路接地电流值（一次值）= 值 × 接地一次 CT 变比 / 3277 |
| 0.002 至 1 Ien | 线路接地电流值（一次值）= 值 × 接地一次 CT 变比 / 32700 |

#### 相功率值计算公式

公式取决于标称相电压范围：

| 标称相电压范围 | 计算公式 |
|----------------|----------|
| 57 至 130 V | 线路相功率值（一次值）= 值 × (相一次 CT 变比 × (相一次 VT 变比 / 相二次 VT 变比)) / (800 × 63) |
| 220 至 480 V | 线路相功率值（一次值）= 值 × 相一次 CT 变比 / (800 × 17) |

#### 接地功率值计算公式

公式取决于标称接地电流和电压范围：

| 接地电流范围 | 电压范围 | 计算公式 |
|-------------|----------|----------|
| 0.1 至 40 Ien | 57 至 130 V | 线路接地功率值 = 值 × (接地一次 CT 变比 × (相一次 VT 变比 / 相二次 VT 变比)) / (800 × 63) |
| 0.1 至 40 Ien | 220 至 480 V | 线路接地功率值 = 值 × 接地一次 CT 变比 / (800 × 17) |
| 0.01 至 8 Ien | 57 至 130 V | 线路接地功率值 = 值 × (接地一次 CT 变比 × (相一次 VT 变比 / 相二次 VT 变比)) / (3277 × 63) |
| 0.01 至 8 Ien | 220 至 480 V | 线路接地功率值 = 值 × 接地一次 CT 变比 / (3277 × 17) |
| 0.002 至 1 Ien | 57 至 130 V | 线路接地功率值 = 值 × (接地一次 CT 变比 × (相一次 VT 变比 / 相二次 VT 变比)) / (32700 × 63) |
| 0.002 至 1 Ien | 220 至 480 V | 线路接地功率值 = 值 × 接地一次 CT 变比 / (32700 × 17) |

#### 频率值计算公式

**频率值 = 1000000 / 值**

#### df/dt 值计算公式

**df/dt 值 = 值 / 1000**

### 3.8.2 最旧故障记录（Page 3EH）

最旧故障记录值数据，通过字读取访问（功能码 03）。

| 地址（十六进制） | 内容 |
|-----------------|------|
| 3E00h | 最旧故障记录 |

## 3.9 错误计数器

### 3.9.1 错误计数器（Page 5AH）

错误计数器通过字读取访问（功能码 03）。

| 地址（十六进制） | 内容 |
|-----------------|------|
| 5A00h | 错误计数器 |

**字描述：**

| 字序号 | 内容 |
|--------|------|
| 1 | 第 1 页错误数 |
| 2 | 第 1 页最后错误地址 |
| 3 | 第 2 页错误数 |
| 4 | 第 2 页最后错误地址 |
| 5 | 第 3 页错误数 |
| 6 | 第 3 页最后错误地址 |
| 7 | 校准页错误数 |
| 8 | 校准页最后错误地址 |
| 9 | 数据校验和错误数 |
| 10 | 校准校验和错误数 |

## 4. 映射格式描述

所有值均为十进制，除非另有说明。

### 格式代码表

| 代码 | 描述 |
|------|------|
| F1 | 无符号整数：数值数据 0 至 65535 |
| F2 | 有符号整数：数值数据 -32768 至 32767 |
| F3 | 无符号整数：跳闸/复位曲线类型（十六进制值） |
| F4 | 无符号整数：UART 波特率 |
| F5 | 无符号整数：Modbus 和 DNP3 奇偶校验位 |
| F6-F6D | 无符号整数：继电器 RL1 跳闸配置（第 1-5 部分） |
| F7 | 无符号整数：U 连接模式 |
| F8-F8C | 无符号整数：闭锁逻辑配置（第 1-4 部分） |
| F9 | 无符号整数：远程控制 1 |
| F9A | 无符号整数：远程控制字 3 |
| F9B | 无符号整数：设置组选择 |
| F10 | 无符号整数：2 个 ASCII 字符 |
| F12 | 无符号整数：逻辑输入状态 |
| F13 | 无符号整数：逻辑输出状态 |
| F14-F14D | 无符号整数：RL2-RL8 输出配置 |
| F15-F15B | 无符号整数：数字输入配置（第 1-3 部分） |
| F16 | 无符号整数：接地阈值信息状态 |
| F17 | 无符号整数：相阈值信息状态 |
| F18 | 有符号长整数：数值数据 -2E31 至 (2E31 - 1) |
| F18A | 无符号长整数：数值数据 0 至 (2E32 - 1) |
| F19-F19G | 无符号整数：LED 配置掩码（第 1-8 部分） |
| F20-F20B | 无符号整数：逻辑输入状态（第 1-3 部分） |
| F21 | 无符号整数：软件版本（十进制值） |
| F22 | 无符号整数：内部逻辑数据 |
| F23 | 无符号整数：机器状态 |
| F24 | 无符号整数：通用信息操作模式 |
| F24A | 无符号整数：50/51/67 和 50N/51N/67N 操作模式 |
| F24B | 无符号整数：阈值操作模式 |
| F24C | 无符号整数：32N 保护操作模式 |
| F26 | 无符号整数：默认显示配置 |
| F27 | 无符号整数：RL1-RL8 输出继电器锁存配置和状态 |
| F29 | 无符号整数：Modbus 和 DNP3 停止位数 |
| F30 | 无符号整数：通信状态（IEC 60870-5-103 协议） |
| F31 | 无符号整数：可用扰动记录数 |
| F31A | 无符号整数：默认显示记录数 |
| F31B | 无符号整数：瞬时显示记录数 |
| F32 | 无符号整数：扰动记录配置 |
| F33 | 无符号整数：冷负荷启动阈值 |
| F34 | 无符号整数：阈值复位定时器类型 |
| F35 | 无符号整数：扰动记录状态 |
| F36-F36D | 无符号整数：未确认记忆报警标志（第 1-5 部分） |

# 4. MAPPING FORMAT DESCRIPTION

## 4.1 寄存器映射（F36–F99）

本节定义了 MiCOM P125/P126/P127 保护继电器的寄存器映射，涵盖报警标志、辅助功能、通信配置、保护参数等。

### 4.1.1 报警与状态标志寄存器

#### 未确认记忆报警标志

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F36E | Unsigned integer | 未确认记忆报警标志，第6部分（Bit 0–15：AUX5跳闸至tQ>>） |
| F36F | Unsigned integer | 未确认记忆报警标志，第7部分（Bit 0–15：Q<至未使用） |
| F36G | Unsigned integer | 未确认记忆报警标志，第8部分（Bit 0–3：V2>至tV2>>；Bit 4–15：未使用） |

#### 热过载信息

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F37 | Unsigned integer | Bit 0：热过载报警；Bit 1：热过载跳闸；Bit 2–15：保留 |

#### 辅助功能寄存器

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F38 | Unsigned integer | 辅助功能第1部分（Bit 0–15：SOTF运行至Trip SOTF） |
| F38A | Unsigned integer | 辅助功能第2部分（Bit 0–15：l>>Blocked至CTS time delay） |
| F38B | Unsigned integer | 辅助功能第3部分（Bit 0–15：Aux 5 trip至tQ<<） |

#### 输出继电器与维护模式

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F39 | Unsigned integer | 维护模式输出继电器远程字（Bit 0–8：RL1至RL8；Bit 9–15：保留） |

### 4.1.2 通信与配置寄存器

#### 选择性方案逻辑与远程通信

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F40 | Unsigned integer | 选择性方案逻辑配置（Bit 0–5：tl>>至tle_d>>；Bit 6–15：未使用） |
| F41 | Unsigned integer | 远程通信配置（0：前后MODBUS；1：前MODBUS后IEC 60870-5-103；2：前MODBUS后COURIER；3：前MODBUS后DNP3） |

#### 最大/平均电流与电压时间窗口

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F42 | Unsigned integer | 时间窗口选择（十进制值：5/10/15/30/60分钟） |

#### 断路器与重合器状态

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F43 | Unsigned integer | Bit 0–15：CB操作时间越限至重合器重新初始化 |

#### 硬件报警与数字输入

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F45 | Unsigned integer | 硬件报警继电器状态（Bit 0–12：看门狗运行至变压器偏移故障） |
| F46 | Unsigned integer | le谐波含量提取（Bit 0：计算激活；Bit 1–15：保留） |
| F47 | Unsigned integer | 数字输入操作模式（Bit x=0：失电激活；=1：得电激活） |

### 4.1.3 布尔方程与校准

#### 布尔方程状态

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F48 | Unsigned integer | 布尔方程状态（Bit 0：保留；Bit 1–10：方程A–H及瞬时方程；Bit 11–15：保留） |

#### 校准与数字输入类型

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F49 | Unsigned integer | 校准状态标志（0：校准KO；1：校准OK） |
| F51 | Unsigned integer | 数字输入信号类型（0：DC；1：AC） |
| F52 | Unsigned integer | 日期时间格式（0：内部格式；1：IEC） |

#### 通信速率

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F53 | Unsigned integer | IEC 60870-5-103和DNP3通信速率（波特率） |

**IEC 60870-5-103速率：** 0=9600, 1=19200
**DNP3.0速率：** 0=1200, 1=2400, 2=4800, 3=9600, 4=19200, 5=38400

### 4.1.4 数字输入配置模式

#### 数字输入配置第1部分（F54）

| 位 | 功能 | 操作模式 |
|----|------|----------|
| Bit 0 | 逻辑选择1 | 仅电平，不可配置(0) |
| Bit 1 | 逻辑选择2 | 仅电平，不可配置(0) |
| Bit 2 | 继电器去锁存 | 仅电平，不可配置(0) |
| Bit 3 | CB位置(52a) | 仅电平，不可配置(0) |
| Bit 4 | CB位置(52b) | 仅电平，不可配置(0) |
| Bit 5 | 外部CB故障 | 仅电平，不可配置(0) |
| Bit 6–9 | tAux 1–2 / 阻塞逻辑1–2 | 仅电平，不可配置(0) |
| Bit 10 | 扰动记录启动 | 仅边沿，不可配置(1) |
| Bit 11 | 冷负荷启动 | 仅电平，不可配置(0) |
| Bit 12 | 设置组切换 | 0→输入 / 1→菜单 |
| Bit 13 | 重合器锁定 | 仅电平，不可配置(0) |
| Bit 14 | 热状态复位 | 仅边沿，不可配置(1) |
| Bit 15 | 跳闸回路监视 | 仅电平，不可配置(0) |

#### 数字输入配置第2部分（F54A）

| 位 | 功能 | 操作模式 |
|----|------|----------|
| Bit 0 | 启动断路器故障定时器 | 仅电平，不可配置(0) |
| Bit 1 | 维护模式 | 仅电平，不可配置(0) |
| Bit 2–3 | tAux 3–4 | 仅电平，不可配置(0) |
| Bit 4 | 保留 | — |
| Bit 5 | 手动合闸 | 仅电平，不可配置(0) |
| Bit 6 | 本地模式 | 仅电平，不可配置(0) |
| Bit 7 | 同步 | 仅电平，不可配置(0) |
| Bit 8–15 | tAux 5–C | 可配置 |

#### 数字输入配置第3部分（F54B）

| 位 | 功能 | 操作模式 |
|----|------|----------|
| Bit 0 | 控制跳闸(1) | 可配置 |
| Bit 1 | 控制合闸(1) | 可配置 |
| Bit 2 | LED复位(0) | 可配置 |
| Bit 3–15 | 未使用 | — |

### 4.1.5 设置组与继电器配置

#### 活动设置组

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F55 | Unsigned integer | 活动组（0：组1→组2切换；1–8：组1–8） |

#### 故障安全与反相继电器

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F56 | Unsigned integer | Bit x=0：继电器正常失电；Bit x=1：继电器正常得电（Bit 0–7：RL1–RL8；Bit 8–15：保留） |

### 4.1.6 保护功能配置

#### 重合器循环配置

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F57 | Unsigned integer | 循环1–4配置（每循环2位：跳闸并初始化/阻塞跳闸） |

#### SOTF与51V配置

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F58 | Unsigned integer | SOTF配置（Bit 0：启动I>>；Bit 1：启动I>>>；Bit 15：SOTF开/关） |
| F59 | Unsigned integer | 51V配置（Bit 0：(U< OR V2>) & I>>；Bit 1：(U<< OR V2>>) & I>>） |

#### VTS配置

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F60 | Unsigned integer | VTS配置（Bit 0：VTS报警；Bit 1：VTS阻塞51V；Bit 2：VTS阻塞使用VT的保护） |

### 4.1.7 跳闸源与LED状态

#### RL1跳闸继电器启动源

F61寄存器定义了65种跳闸源标识（01–65），包括：
- 01：远程X1跳闸
- 02：热过载跳闸
- 03–08：过流保护跳闸（I>、I>>、I>>>、le>、le>>、le>>>）
- 09–20：欠流/电压/功率跳闸
- 21–49：辅助跳闸与逻辑方程跳闸
- 50–65：高级保护跳闸（le_d>、P<、Q>、df/dt、V2>等）

#### LED状态

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F62 | Unsigned integer | LED状态（Bit=0：LED不活跃；Bit 0–7：Trip LED至LED 8） |

### 4.1.8 语言与报警抑制

#### 语言选择

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F63 | Unsigned integer | 语言（00–14：法语至土耳其语；其他：默认语言） |

#### 报警抑制

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F64 | Unsigned integer | 报警抑制第1部分（Bit 0–14：tAux 1–C、控制跳闸、[79]外部锁定、I<抑制） |
| F64A | Unsigned integer | 报警抑制第2部分（Bit 0–14：布尔方程A–H、U<、U<<、P<、Q<抑制） |
| F64B | Unsigned integer | 报警抑制第3部分（Bit 0–10：F1–F6、F out、tU>、tU>>、tV2>、tV2>>抑制） |

### 4.1.9 VTS方向性与相序

#### VTS方向性转换

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F65 | Unsigned integer | VTS方向→非方向（Bit 0–7：I>至le_d>>非方向选择） |

#### 相序

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F66 | Unsigned integer | 相序（0：正常A_B_C；1：反向A_C_B） |

### 4.1.10 频率保护

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F67 | Unsigned integer | 频率保护（Bit 0：首次越限信息；Bit 1：启动信息；Bit 2：跳闸信息） |
| F68 | Unsigned integer | 频率操作模式（0：无；1：欠频保护81<；2：过频保护81>） |
| F69 | Unsigned integer | 频率测量状态（Bit 0：F out；Bit 1：因U min导致F out） |

### 4.1.11 布尔方程操作符与操作数

#### 操作符

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F70 | Unsigned integer | 布尔方程第1操作符（0：无；1：NOT） |
| F71 | Unsigned integer | 布尔方程其他操作符（0：OR；1：OR NOT；2：AND；3：AND NOT） |

#### 操作数（F72）

F72寄存器定义了121个操作数（0–121），包括：
- 0：NULL
- 1–22：电流保护操作数（I>、I>>、I>>>、le>、le>>、le>>>、I2>等）
- 23–26：热保护与欠流操作数
- 27–36：电压保护操作数（U>、U>>、U<、U<<、Ue>>>等）
- 37–46：断线、重合器跳闸、辅助定时器
- 47–58：功率与频率操作数（P>、F1–F6）
- 59–67：VTS、辅助输入操作数
- 68–79：数字输入操作数
- 80–121：高级保护操作数（le_d>、df/dt、Q>、V2>、通信命令等）

### 4.1.12 扰动记录与事件配置

#### 扰动记录启动源

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F73 | Unsigned integer | 扰动记录启动源（0：无；1：保护跳闸；2：瞬时保护；3：通信命令；4：逻辑输入；5：无扰动；6：HMI命令） |

#### IEC 60870-5-103通信配置

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F74 | Unsigned integer | 自发事件使能（Bit 0：IEC only；Bit 1：Private） |
| F75 | Unsigned integer | 测量值传输使能（Bit 0：ASDU3.4；Bit 1：ASDU 9；Bit 2：其他） |
| F78 | Unsigned integer | 通信阻塞（0：使能；1：阻塞；Bit 0：信号与测量；Bit 1：命令） |
| F93 | Unsigned integer | GI选择（0：基本GI；1：高级GI） |
| F95 | Unsigned integer | 通用启动/跳闸信息（Bit 0：通用启动；Bit 1：通用跳闸） |

### 4.1.13 日期时间同步

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F76 | Unsigned integer | 日期时间同步模式（0：自动优先级；1：仅IRIG-B；2：仅逻辑输入；3：仅通信后端口1；4：仅通信后端口2） |
| F77 | Unsigned integer | IRIG-B模式（0：逻辑；1：调制） |
| F79 | Unsigned integer | 同步源（0：无；1：IRIG-B；2：逻辑输入；3：通信后端口1；4：通信后端口2） |

### 4.1.14 可选板与键盘控制

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F80 | Unsigned integer | 可选板（Bit 0：逻辑输入8–12存在；Bit 1：IRIG-B+RS485 2存在） |
| F81 | Unsigned integer | 键盘远程控制字（Bit 0–6：CLEAR至LEFT键；Bit 15：对话框重新初始化） |

### 4.1.15 SOTF与涌流阻塞

#### SOTF参数

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F82 | Unsigned integer | SOTF启动合闸命令类型（Bit 0–6：前端口/后端口通信命令、Ctrl Close逻辑输入、SOTF逻辑输入、重合器/HMI命令、后端口2） |

#### 涌流阻塞配置

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F83 | Unsigned integer | 涌流阻塞配置（Bit 0–15：I、I>>、I>>>、le>、le>>、le>>>、I2>、I2>>、I2>>>、le_d>、le_d>>） |

### 4.1.16 测量与标签配置

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F84 | Unsigned integer | VT保护（0：V P-P；1：V P-N） |
| F85 | Unsigned integer | 相线与接地标签（0：L1,L2,L3,N；1：A,B,C,o；2：R,S,T,E） |
| F86 | Unsigned integer | U<和U<<由52a抑制（Bit 0：U<抑制；Bit 1：U<<抑制） |
| F87 | Unsigned integer | 冷负荷启动模式（Bit 0：CLPU输入检测；Bit 1：自动检测） |
| F88 | Unsigned integer | IEEE 32位浮点格式（范围：+3.2E+38至-3.2E+38） |
| F89 | Unsigned integer | IEEE 64位浮点格式 |
| F90 | Unsigned integer | 相别指定（0：无；1–8：A相至接地） |
| F91 | Unsigned integer | 测量模式（1–4：象限1–4，P/Q方向组合） |
| F92 | Unsigned integer | CTS激活与模式（0：CTS抑制；1：I2/I1；2：零序电流；3：差动电流；4：接地电流） |

### 4.1.17 自检与状态寄存器

| 寄存器 | 类型 | 说明 |
|--------|------|------|
| F94 | Unsigned integer | df/dt保护标志（Bit 0–5：df/dt1–6） |
| F96 | Unsigned integer | F1值（小于100(1.00%)时，Td需求等于lam Td需求） |
| F97 | Unsigned integer | 私有格式日期（4字：字1&2=自1994/01/01秒数；字3&4=毫秒） |
| F98 | Unsigned integer | 辅助电源自检状态（Bit 0–5：-3V3至0V超出范围） |
| F99 | Unsigned integer | 变压器自检状态（Bit 0–8：变压器1–9故障） |

---

## 4.2 扰动记录上传

### 4.2.1 MODBUS请求定义

上传扰动记录需按以下顺序执行请求：

1. **（可选）**：查询可用扰动记录数量
2. **（必需）**：发送记录编号和通道编号请求
3. **（必需）**：发送一个或多个请求上传扰动记录数据（取决于采样数）
4. **（必需）**：发送请求上传索引帧

### 4.2.2 查询扰动记录数量

| 从站编号 | 功能码 | 字地址 | 字数 | CRC |
|----------|--------|--------|------|-----|
| Xx | 03h | 3Dh 00 | 00 24h | xx xx |

**错误码：** EVT_NOK(OF)：无可用记录
**注意：** 若可用记录少于5条，未使用字将包含零。

### 4.2.3 服务请求

上传扰动记录通道采样前必须发送此请求，用于获取记录编号、通道编号及通道采样数。

| 从站编号 | 功能码 | 字地址 | 字数 | CRC |
|----------|--------|--------|------|-----|
| xx | 03h | 参考映射 | 00 13h | xx xx |

**错误码：**
- CODEDEF_RAM(02)：故障
- CODE_EVT_NOK(03)：无可用扰动记录

### 4.2.4 扰动记录上传请求

| 从站编号 | 功能码 | 字地址 | 字数 | CRC |
|----------|--------|--------|------|-----|
| xx | 03h | 参考映射 | 01 to 7Dh | xx xx |

**错误码：**
- CODE_DEP_DATA(04)：请求的扰动数据编号大于存储编号
- CODE_SERVER_NOK(05)：未发送扰动记录和通道编号的服务请求

### 4.2.5 索引帧上传请求

| 从站编号 | 功能码 | 字地址 | 字数 | CRC |
|----------|--------|--------|------|-----|
| xx | 03h | 22h 00 | 00 07h | xx xx |

**错误码：** CODE_SERVER_NOK(05)：未发送扰动记录和通道编号的服务请求

### 4.2.6 检索最旧未确认事件

两种方式：
- 检索最旧未确认事件
- 检索指定事件

| 从站编号 | 功能码 | 字地址 | 字数 | CRC |
|----------|--------|--------|------|-----|
| xx | 03h | 36h 00 | 00 09h | xxxxxxxxxxxx |

**错误码：** EVT_EN_COURS_ECRIT(5)：事件正在写入保存RAM

**事件确认机制：**
- **自动确认：** 远程命令帧(F9)的Bit12设为0，检索时自动确认
- **非自动确认：** 远程命令帧(F9)的Bit12设为1，检索时不确认；需另发远程命令（Bit13=1）确认

### 4.2.7 检索指定事件

| 从站编号 | 功能码 | 字地址 | 字数 | CRC |
|----------|--------|--------|------|-----|
| Xx | 03h | 参考映射 | 00 09h | xxxxxxxxxxxx |

**错误码：** EVT_EN_COURS_ECRIT(5)：事件正在写入保存RAM
**注意：** 此检索不确认事件。

### 4.2.8 故障记录检索

两种方式：
- 检索最旧未确认故障记录
- 检索指定故障记录

#### 4.2.8.1 检索最旧未确认故障记录

| 从站编号 | 功能码 | 字地址 | 字数 | CRC |
|----------|--------|--------|------|-----|
| Xx | 03h | 3Eh 00 | 00 18h | xxxxxxxxxxxx |

**故障确认机制：**
- **自动确认：** 远程命令帧(F9)的Bit12=0，检索时自动确认
- **非自动确认：** 远程命令帧(F9)的Bit12=1，检索时不确认；需另发远程命令（Bit14=1）确认

#### 4.2.8.2 检索指定故障记录

| 从站编号 | 功能码 | 字地址 | 字数 | CRC |
|----------|--------|--------|------|-----|
| Xx | 03h | 参考映射 | 00 18h | xx..................xx |

**注意：** 此检索不确认故障记录。

---

## 1. IEC 60870-5-103 协议

### 1.1 通用信息

消息表示包含以下关联信息：
- **INF**：信息编号
- **TYP**：ASDU类型
- **COT**：传输原因
- **FUN**：功能编号

### 1.2 自发消息

自发消息包含继电器生成的事件子集，仅考虑最高优先级事件。事件总是在信息上升沿生成，部分也可在下降沿生成（标记为*的仅上升沿生成）。

### 1.2.1 带时间标签的消息

两种ASDU类型：
- **ASDU 1**：带时间标签的消息
- **ASDU 2**：带相对时间的带时间标签消息

**功能编号分配：**
- FUN 160/161：公共范围（电流/电压保护数据）
- FUN 168/169：私有范围（电流/电压保护数据）

### 1.2.2 状态指示（监视方向）

#### P127 + P126 + P125 通用状态

| 功能 | FUN | INF | TYP | COT | 边沿 |
|------|-----|-----|-----|-----|------|
| LED复位 | 160 | 19 | 1 | 1 | * |
| 首次报警确认 | 168 | 53 | 1 | 1 | * |
| 所有报警确认 | 168 | 52 | 1 | 1 | * |
| 信号&测量阻塞激活 | 160 | 20 | 1 | 1 | ↑↓ |
| 命令阻塞激活 | 168 | 151 | 1 | 1 | ↑↓ |
| 本地参数设置激活 | 160 | 22 | 1 | 1 | ↑↓ |
| 维护模式激活 | 168 | 7 | 1 | 1 | ↑↓ |
| 设置组1激活 | 160 | 23 | 1 | 1 | ↑↓ |
| 设置组2激活 | 160 | 24 | 1 | 1 | ↑↓ |
| 辅助输入1–4 | 160 | 27–30 | 1 | 1 | ↑↓ |
| 逻辑输入1–4 | 168 | 160–163 | 1 | 1 | ↑↓ |
| 逻辑输出1–6 | 168 | 176–182 | 1 | 1 | ↑↓ |
| 看门狗 | 168 | 180 | 1 | 1 | ↑↓ |
| 时间同步 | 168 | 226 | 1 | 1 | * |
| 逻辑选择性1–2 | 168 | 28–29 | 1 | 1 | ↑↓ |
| 逻辑阻塞1–2 | 168 | 30–31 | 1 | 1 | ↑↓ |
| 锁存继电器 | 168 | 230 | 1 | 1 | * |
| 解锁继电器 | 168 | 231 | 1 | 1 | — |
| 通用复位 | 168 | 232 | 1 | 1 | * |

#### P127 + P126 附加状态

| 功能 | FUN | INF | TYP | COT | 边沿 |
|------|-----|-----|-----|-----|------|
| 重合器激活 | 160 | 16 | 1 | 1 | ↑↓ |
| 辅助输入5–7 | 168 | 96–98 | 1 | 1 | ↑↓ |
| 逻辑输入5–7 | 168 | 164–166 | 1 | 1 | ↑ |
| 逻辑输出7–8 | 168 | 183–184 | 1 | 1 | ↑↓ |
| 热状态复位 | 168 | 6 | 1 | 1 | * |

#### P127 仅（可选板）

| 功能 | FUN | INF | TYP | COT | 边沿 |
|------|-----|-----|-----|-----|------|
| 辅助输入8–12 | 168 | 99–103 | 1 | 1 | ↑↓ |
| 逻辑输入8–C | 168 | 167–171 | 1 | 1 | ↑↓ |
| 设置组3–8激活 | 160/168 | 25–26/41–44 | 1 | 1 | ↑↓ |
| 设置组复制成功 | 168 | 240 | 1 | 1 | * |

### 1.2.3 监视指示（监视方向）

| 功能 | FUN | INF | TYP | COT | 边沿 |
|------|-----|-----|-----|-----|------|
| 跳闸回路监视 | 160 | 36 | 1 | 1 | ↑↓ |
| 组警告（轻微硬件报警） | 160 | 46 | 1 | 1 | ↑↓ |
| 组报警（严重硬件报警） | 160 | 47 | 1 | 1 | ↑↓ |

### 1.2.4 启动指示（监视方向）

#### P127 + P126 + P125 通用启动

| 功能 | FUN | INF | TYP | COT | 边沿 |
|------|-----|-----|-----|-----|------|
| 启动 IN> | 168 | 12 | 2 | 1 | ↑↓ |
| 启动 IN>> | 168 | 13 | 2 | 1 | ↑↓ |
| 启动 IN>>> | 168 | 14 | 2 | 1 | ↑↓ |
| 启动/启动 N | 160 | 67 | 2 | 1 | ↑↓ |
| 启动 UN>> | 169 | 14 | 2 | 1 | ↑↓ |
| 启动 PN> | 169 | 84 | 2 | 1 | ↑↓ |
| 启动 PN>> | 169 | 85 | 2 | 1 | ↑↓ |

#### P127 + P126 附加启动

| 功能 | FUN | INF | TYP | COT | 边沿 |
|------|-----|-----|-----|-----|------|
| 启动 I> | 168 | 9 | 2 | 1 | ↑↓ |
| 启动 I>> | 168 | 10 | 2 | 1 | ↑↓ |
| 启动 I>>> | 168 | 11 | 2 | 1 | ↑↓ |
| 启动 I< | 168 | 73 | 2 | 1 | ↑↓ |
| 启动 I2> | 168 | 57 | 2 | 1 | ↑↓ |
| 启动 I2>> | 168 | 74 | 2 | 1 | ↑↓ |
| 启动 I2>>> | 168 | 76 | 2 | 1 | ↑↓ |
| 通用启动/启动 | 160 | 84 | 2 | 1 | ↑↓ |
| 启动热保护 | 168 | 15 | 2 | 1 | ↑↓ |
| 启动断线 | 168 | 38 | 2 | 1 | ↑↓ |

#### P127 + P126 附加启动（续）

| 功能 | FUN | INF | TYP | COT | 边沿 |
|------|-----|-----|-----|-----|------|
| CB操作时间 | 168 | 59 | 2 | 1 | ↑ |
| CB操作次数 | 168 | 60 | 2 | 1 | ↑ |
| SA2n | 168 | 61 | 2 | 1 | ↑ |
| CB合闸时间 | 168 | 63 | 2 | 1 | ↑ |
| CB外部故障(SF6低) | 168 | 224 | 2 | 1 | ↑ |
| 冷负荷启动 | 168 | 37 | 2 | 1 | ↑ |
| 启动tBF | 168 | 70 | 2 | 1 | ↑ |

#### P127 仅启动

| 功能 | FUN | INF | TYP | COT | 边沿 |
|------|-----|-----|-----|-----|------|
| 启动 IN>>> | 168 | 24 | 2 | 1 | ↑ |
| 启动 U< | 169 | 73 | 2 | 1 | ↑ |
| 启动 U<< | 169 | 100 | 2 | 1 | ↑ |
| 启动 U> | 169 | 9 | 2 | 1 | ↑ |
| 启动 U>> | 169 | 10 | 2 | 1 | ↑ |
| 51V: I>>阻塞 | 169 | 134 | 2 | 1 | ↑ |
| 51V: I>>>阻塞 | 169 | 135 | 2 | 1 | ↑ |
| 启动 VTS | 169 | 136 | 2 | 1 | ↑ |
| 启动 V2> | 169 | 137 | 2 | 1 | ↑ |
| 启动 V2>> | 169 | 138 | 2 | 1 | ↑ |
| 启动 CTS | 160 | 32 | 2 | 1 | ↑ |
| 启动 P> | 169 | 150 | 2 | 1 | ↑ |
| 启动 P>> | 169 | 151 | 2 | 1 | ↑ |
| 启动 P< | 169 | 154 | 2 | 1 | ↑ |
| 启动 P<< | 169 | 155 | 2 | 1 | ↑ |
| 启动 Q> | 169 | 158 | 2 | 1 | ↑ |
| 启动 Q>> | 169 | 159 | 2 | 1 | ↑ |
| 启动 Q< | 169 | 162 | 2 | 1 | ↑ |
| 启动 Q<< | 169 | 163 | 2 | 1 | ↑ |
| 涌流阻塞 | 168 | 225 | 2 | 1 | ↑ |
| 启动 F1–F6 | 169 | 112–122 | 2 | 1 | ↑ |
| 非测量频率 | 169 | 124 | 2 | 1 | ↑ |

### 1.2.5 总查询（GI）响应

#### 状态指示（COT=9）

| 功能 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 本地参数设置激活 | 160 | 22 | 1 | 9 |
| 信号&测量阻塞激活 | 160 | 20 | 1 | 9 |
| 命令阻塞激活 | 168 | 151 | 1 | 9 |
| 维护模式激活 | 168 | 7 | 1 | 9 |
| 设置组1–2激活 | 160 | 23–24 | 1 | 9 |
| 辅助输入1–7 | 160/168 | 27–30/96–98 | 1 | 9 |
| 逻辑输入1–5 | 168 | 160–164 | 1 | 9 |
| 逻辑输出1–6 | 168 | 176–182 | 1 | 9 |
| 看门狗输出 | 168 | 180 | 1 | 9 |

### 1.2.6 故障指示（监视方向）

以下指示仅在通信菜单中选择了"高级GI"选项时发送至主站。

| 功能 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 通用跳闸 | 160 | 68 | 2 | 9 |
| 跳闸 IN> | 160 | 92 | 2 | 9 |
| 跳闸 IN>> | 160 | 93 | 2 | 9 |
| 跳闸 IN>>> | 168 | 22 | 2 | 9 |
| 跳闸 UN>>> | 169 | 22 | 2 | 9 |
| 跳闸 PN> | 169 | 86 | 2 | 9 |
| 跳闸 PN>> | 169 | 87 | 2 | 9 |
| 跳闸 L1–L3 | 160 | 69–71 | 2 | 9 |
| 跳闸 I> | 160 | 90 | 2 | 9 |
| 跳闸 I>> | 160 | 91 | 2 | 9 |
| 跳闸 I>>> | 168 | 19 | 2 | 9 |
| 跳闸 I< | 168 | 23 | 2 | 9 |
| 跳闸 I2> | 168 | 58 | 2 | 9 |
| 跳闸 I2>> | 168 | 75 | 2 | 9 |
| 跳闸 I2>>> | 168 | 77 | 2 | 9 |
| 跳闸热保护 | 168 | 16 | 2 | 9 |
| 断路器故障跳闸 | 160 | 85 | 2 | 9 |
| 断线 | 168 | 39 | 2 | 9 |
| 本地模式(输入) | 168 | 40 | 2 | 9 |
| 手动合闸(SOTF) | 168 | 238 | 2 | 9 |
| SOTF跳闸 | 168 | 239 | 2 | 9 |
| 冷负荷启动 | 168 | 37 | 2 | 9 |
| 逻辑方程A–H跳闸 | 168 | 144–147/196–199 | 2 | 9 |

#### P127 仅故障指示

| 功能 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 跳闸 IN>>> | 168 | 25 | 2 | 9 |
| 跳闸 U< | 169 | 23 | 2 | 9 |
| 跳闸 U<< | 169 | 101 | 2 | 9 |
| 跳闸 U> | 169 | 90 | 2 | 9 |
| 跳闸 U>> | 169 | 91 | 2 | 9 |
| 跳闸 P> | 169 | 152 | 2 | 9 |
| 跳闸 P>> | 169 | 153 | 2 | 9 |
| 跳闸 P< | 169 | 156 | 2 | 9 |
| 跳闸 P<< | 169 | 157 | 2 | 9 |
| 跳闸 Q> | 169 | 160 | 2 | 9 |
| 跳闸 Q>> | 169 | 161 | 2 | 9 |
| 跳闸 Q< | 169 | 164 | 2 | 9 |
| 跳闸 Q<< | 169 | 165 | 2 | 9 |
| 跳闸 F1–F6 | 169 | 113–123 | 2 | 9 |
| 跳闸 dFdT1–6 | 169 | 128–133 | 2 | 9 |

### 1.2.7 P127 仅设置组状态（COT=9）

| 功能 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 设置组3激活 | 160 | 25 | 1 | 9 |
| 设置组4激活 | 160 | 26 | 1 | 9 |
| 设置组5激活 | 168 | 41 | 1 | 9 |
| 设置组6激活 | 168 | 42 | 1 | 9 |
| 设置组7激活 | 168 | 43 | 1 | 9 |
| 设置组8激活 | 168 | 44 | 1 | 9 |

# IEC 60870-5-103 数据库 - MiCOM P125/P126/P127

## 自动重合闸指示（监视方向）

### P127 + P126 通用指示

| 描述 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 短时间自动重合闸使断路器"ON" | 160 | 128 | 1 | 1 ↑↓ |
| 长时间自动重合闸使断路器"ON" | 160 | 129 | 1 | 1 ↑↓ |
| 自动重合闸内部锁定 | 160 | 130 | 1 | 1 ↑↓ |
| 自动重合闸外部锁定 | 168 | 68 | 1 | 1 ↑↓ |
| 自动重合闸成功 | 168 | 64 | 1 | 1 ↑↓ |
| 断路器在 O/O（"闭合"）位置 | 168 | 33 | 1 | 1 ↑↓ |
| 断路器在 F/O（"断开"）位置 | 168 | 34 | 1 | 1 ↑↓ |
| 跳闸 TC | 168 | 1 | 1 | 1 ↑↓ |
| 合闸 TC | 168 | 2 | 1 | 1 ↑↓ |

### P127 + P126 锁定与位置指示（COT=9）

| 描述 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 自动重合闸内部锁定 | 160 | 130 | 1 | 9 |
| 自动重合闸外部锁定 | 168 | 68 | 1 | 9 |
| 断路器在 O/O（"闭合"）位置 | 168 | 33 | 1 | 9 |
| 断路器在 F/O（"断开"）位置 | 168 | 34 | 1 | 9 |

## 系统状态（1.3）

系统状态通过[[总召唤（GI）]]的应答提供。继电器状态信息为 Class 1 数据，在总召唤期间系统性地发送至主站。

总召唤后处理的数据列表是自发消息列表的子集，这些数据在上升沿和下降沿生成。

### P127 + P126 系统状态指示（COT=9）

| 描述 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 自动重合闸激活 | 160 | 16 | 1 | 9 |
| 辅助输入 5 | 168 | 96 | 1 | 9 |
| 辅助输入 6 | 168 | 97 | 1 | 9 |
| 辅助输入 7 | 168 | 98 | 1 | 9 |
| 逻辑输入 6 | 168 | 165 | 1 | 9 |
| 逻辑输入 7 | 168 | 166 | 1 | 9 |
| 逻辑输出 7 | 168 | 183 | 1 | 9 |
| 逻辑输出 8 | 168 | 184 | 1 | 9 |

### P127 专用（可选板卡）系统状态指示（COT=9）

| 描述 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 辅助输入 8 | 168 | 99 | 1 | 9 |
| 辅助输入 9 | 168 | 100 | 1 | 9 |
| 辅助输入 10 | 168 | 101 | 1 | 9 |
| 辅助输入 11 | 168 | 102 | 1 | 9 |
| 辅助输入 12 | 168 | 103 | 1 | 9 |
| 逻辑输入 8 | 168 | 167 | 1 | 9 |
| 逻辑输入 9 | 168 | 168 | 1 | 9 |
| 逻辑输入 A | 168 | 169 | 1 | 9 |
| 逻辑输入 B | 168 | 170 | 1 | 9 |
| 逻辑输入 C | 168 | 171 | 1 | 9 |

## 监视指示（监视方向）

### P127 + P126 监视指示（COT=9）

| 描述 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 跳闸回路监视 | 160 | 36 | 1 | 9 |
| 组警告（轻微硬件告警） | 160 | 46 | 1 | 9 |
| 组告警（严重硬件告警） | 160 | 47 | 1 | 9 |

## 启动指示（监视方向）

### P127 + P126 + P125 通用启动指示（TYP=2, COT=9）

| 描述 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 启动/启动 N | 160 | 67 | 2 | 9 |
| 通用启动/启动 | 160 | 84 | 2 | 9 |
| 启动 IN> | 168 | 12 | 2 | 9 |
| 启动 IN>> | 168 | 13 | 2 | 9 |
| 启动 IN>>> | 168 | 14 | 2 | 9 |
| 启动 UN>>> | 169 | 14 | 2 | 9 |
| 启动 PN> | 169 | 84 | 2 | 9 |
| 启动 PN>> | 169 | 85 | 2 | 9 |

### P127 + P126 启动指示（TYP=2, COT=9）

| 描述 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 启动 I> | 168 | 9 | 2 | 9 |
| 启动 I>> | 168 | 10 | 2 | 9 |
| 启动 I>>> | 168 | 11 | 2 | 9 |
| 启动 I< | 168 | 73 | 2 | 9 |
| 启动 I2> | 168 | 57 | 2 | 9 |
| 启动 I2>> | 168 | 74 | 2 | 9 |
| 启动 I2>>> | 168 | 76 | 2 | 9 |
| 启动热保护 | 168 | 15 | 2 | 9 |

### P127 专用启动指示（TYP=2, COT=9）

| 描述 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 启动 IN>>> | 168 | 24 | 2 | 9 |
| 启动 U> | 169 | 9 | 2 | 9 |
| 启动 U>> | 169 | 10 | 2 | 9 |
| 启动 U< | 169 | 73 | 2 | 9 |
| 启动 U<< | 169 | 100 | 2 | 9 |
| 启动 CTS | 160 | 32 | 2 | 9 |
| 51V: I>> 闭锁 | 169 | 134 | 2 | 9 |
| 51V: I>>> 闭锁 | 169 | 135 | 2 | 9 |
| 启动 VTS | 169 | 136 | 2 | 9 |
| 启动 V2> | 169 | 137 | 2 | 9 |
| 启动 V2>> | 169 | 138 | 2 | 9 |
| 涌流闭锁 | 168 | 225 | 2 | 9 |
| 启动 F1-F6 | 169 | 112-122 | 2 | 9 |
| 非测量频率 | 169 | 124 | 2 | 9 |
| 启动 P>/P>>/P< | 169 | 150/151/154 | 2 | 9 |
| 启动 P<< | 169 | 155 | 2 | 9 |
| 启动 Q>/Q>>/Q</Q<< | 169 | 158/159/162/163 | 2 | 9 |

## 处理命令（1.4）

### 系统命令（1.4.1）

#### 同步命令 - ASDU 6

```
FUN<255>; INF<0>; TYP<6>; COT<8>
```

- 可发送至特定继电器或全局广播
- 主站发送的时间为帧的第一个比特时间，继电器根据帧传输延迟校正后同步
- 继电器更新后发送确认信息，返回当前新时间

#### 总召唤初始化命令 - ASDU 7

```
FUN<255>; INF<0>; TYP<7>; COT<9>
```

- 启动继电器[[总召唤（GI）]]
- 继电器发送包含继电器状态的数据列表
- GI 命令包含扫描编号，包含在 GI 周期应答中
- 若数据在 GI 提取前刚变化，新状态发送至主站
- GI 周期中产生事件时，事件优先发送，GI 周期暂时中断
- GI 结束：发送 ASDU 8 至主站
- 若 GI 周期中收到另一 GI 初始化命令，前次应答停止，新 GI 周期开始

### 通用命令（1.4.2）

#### 控制方向 - ASDU 20

```
P127 + P126 + P125
FUN<160>; INF<19>; TYP<20>; COT<20>
```

**通用命令列表：**

| 描述 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| LED 复位（确认前面板所有告警） | 160 | 19 | 20 | 20 |
| 定值组 1 | 160 | 23 | 20 | 20 |
| 定值组 2 | 160 | 24 | 20 | 20 |
| 跳闸 TC | 168 | 1 | 20 | 20 |
| 合闸 TC | 168 | 2 | 20 | 20 |
| 解锁继电器 | 168 | 231 | 20 | 20 |
| 通用复位 | 168 | 232 | 20 | 20 |
| 首个告警确认 | 168 | 53 | 20 | 20 |
| 所有告警确认 | 168 | 52 | 20 | 20 |

**P127 + P126 专用通用命令：**

| 描述 | FUN | INF | TYP | COT |
|------|-----|-----|-----|-----|
| 自动重合闸开/关 | 160 | 16 | 20 | 20 |
| tCOMM1 命令 | 168 | 234 | 20 | 20 |
| tCOMM2 命令 | 168 | 235 | 20 | 20 |
| tCOMM3 命令 | 168 | 227 | 20 | 20 |
| tCOMM4 命令 | 168 | 228 | 20 | 20 |
| 定值组 3-8 | 160/168 | 25-44 | 20 | 20 |
| 定值组复制 | 168 | 240 | 20 | 20 |

**命令执行规则：**
- 定值组复制命令须与地址 664h（源定值组）和 665h（目标定值组）的数据映射配合使用
- 执行命令后，继电器发送包含执行结果的确认消息
- 若命令导致状态变化，须以 COT=12（远程操作）的 ASDU 1 发送
- 若在发送确认前收到另一命令，该命令将被丢弃
- 未处理的命令被拒绝并发送否定确认

### 私有命令 - 定值管理（1.4.3）

#### 定值读取 ASDUs（1.4.3.1）

**ASDU 140 (8Ch) - 16 或 32 位值读取：**
- FUN 字段：从页面起始处定义的测量值或参数偏移量
- INF 字段：页面编号

**定值读取应答 ASDUs：**

| ASDU | 描述 | 适用页面 |
|------|------|----------|
| ASDU 17 (11h) | 16 位模拟保护参数（低字节+高字节+4 字节时标） | 参数页 1,2,3,5,6,36,38,40,42,44,46,48,50 |
| ASDU 49 (31h) | 16 位模拟保护信号（MW 字段+4 字节时标） | 信号和测量页 0,35 |
| ASDU 169 (A9h) | 32 位模拟保护参数（低字+高字+QDS+4 字节时标） | 参数页 1,2,3,6,36,38,40,42,44,46,48,50 |
| ASDU 4 | 32 位浮点模拟保护参数（低字+高字+相对日期=0+FAN=0+4 字节时标） | 信号和测量页 0,35 |

#### 定值写入 ASDUs（1.4.3.2）

| ASDU | 描述 |
|------|------|
| ASDU 144 (90h) | 16 位模拟保护值写入（低字节+高字节） |
| ASDU 201 (C9h) | 32 位模拟保护值写入（低字+高字） |

**写入应答 ASDUs：**
- ASDU 144 应答：ASDU 17（16 位参数+时标）
- ASDU 201 应答：ASDU 169（32 位参数+QDS+时标）

#### 错误消息（1.4.3.3）

定值管理错误通过"拒绝电报"返回，为特殊 ASDU 49（FUN=7Fh, INF=FFh），错误代码包含在 MW 值中。

**P127 拒绝原因：**

| 拒绝原因 | 含义 |
|----------|------|
| 80H 01H | 命令或指示锁定激活时收到消息 |
| 80H 06H | 未知命令；结构类型（DT 字段）无效 |
| 80H 07H | 未知参数地址 |
| 80H 0AH | 接收消息中的值错误 |
| 80H 0BH | 硬件或软件选项不存在 |
| 80H 15H | 日期、时间无效（>30 天、>24 小时等） |
| 80H 30H | 消息中的数据类型错误 |
| 80H 33H | 消息中的 INF 字段错误 |
| 80H 64H | 无效命令：功能组未配置 |
| 80H 72H | 控制功能无法分配 |

## 继电器重新初始化（1.5）

继电器重新初始化时发送至主站的消息：

| 消息 | 编码 | 可用性 |
|------|------|--------|
| 继电器启动/重启 | FUN<160>;INF<5>; TYP<5>; COT<5> | 通用 |
| 复位 CU | FUN<160>;INF<5>; TYP<3>; COT<4> | 通用 |
| 复位 FCB | FUN<160>;INF<5>; TYP<2>; COT<3> | 通用 |

每个继电器识别消息（ASDU 5）包含：
- 制造商名称：8 个 ASCII 字符（"AREVA"）
- 2 个自由字节：十进制格式的"127"、"126"或"125"
- 2 个自由字节：十进制格式的软件版本号（例如 112 对应"11.C"）

## 循环消息（1.6）

仅测量值可存储于循环消息中，存储于通信较低层级，等待主站轮询。

### ASDU 9 循环消息

```
FUN<160>; INF<148>; TYP<9>; COT<2>
```

**换算率：** 2.4 × 额定值 = 4096

| 型号 | 测量值 |
|------|--------|
| P127 + P126 | RMS Ia, RMS Ib, RMS Ic |
| P127 专用 | RMS Ua, RMS Ub, RMS Uc, P, Q, 频率（越限时设为"无效"） |

### ASDU 3 循环消息

```
FUN<160>; INF<147>; TYP<3>; COT<2>
```

**换算率：** 2.4 × 额定值 = 4096

| 测量值 |
|--------|
| RMS IN |
| RMS Un |

### 第一 ASDU 77（私有 ASDU）

```
FUN<168>; INF<209>; TYP<77>; COT<2>
```

**格式：** IEEE 32 位浮点

| 型号 | 测量值 |
|------|--------|
| 通用 | 第一个值：无效 |
| P127 + P126 | I1（模块，单位：V），I2（模块，单位：V），热状态（%），谐波功率 Pe（单位：W），谐波电流 IeCos（单位：A），角度 Ie ^ Ue（单位：度） |
| P127 + P126 | 角度 Ia ^ Ib（单位：度），角度 Ia ^ Ic（单位：度），角度 Ia ^ Ue（单位：度） |
| P127 专用 | 角度 Ia ^ Va/Vb/Vc（单位：度），视在功率（单位：KVA），视在能量（单位：KVAh） |

### 第二 ASDU 77（私有选项激活）

```
FUN<248>; INF<25>; TYP<77>; COT<2>
```

**格式：** IEEE 32 位浮点

**P127 专用能量值：**

| 测量值 | 单位 |
|--------|------|
| 正有功能量 | KWh |
| 负有功能量 | KWh |
| 正无功能量 | KVARh |
| 负无功能量 | KVARh |

## 扰动记录提取（1.7）

MiCOM Px2x 继电器中的 IEC870-5-103 扰动提取符合标准定义。P12y 最大存储扰动记录数为 **5**。

### P127 扰动记录映射

**模拟通道数：8**

| 通道 | 信号 |
|------|------|
| 0 | Ia 电流（L1 相） |
| 1 | Ib 电流（L2 相） |
| 2 | Ic 电流（L3 相） |
| 3 | IN 电流（接地） |
| 4 | Ua 电压 |
| 5 | Ub 电压 |
| 6 | Uc/U0 电压 |
| 7 | 频率 |

**P127 ASDU 29 标签标识符（30 个）：**

| 标签号 | 描述 | FUN | INF |
|--------|------|-----|-----|
| 1 | 通用启动 | 160 | 84 |
| 2 | 通用跳闸 | 160 | 68 |
| 3 | CB 故障 | 160 | 85 |
| 4 | tI> | 160 | 90 |
| 5 | tI>> | 160 | 92 |
| 6 | tIN>（接地） | 160 | 92 |
| 7 | tIN>>（接地） | 160 | 93 |
| 8 | PN> | 168 | 86 |
| 9 | PN>> | 168 | 87 |
| 10-21 | 逻辑输入 1-12 | 168 | 160-171 |
| 22-30 | 逻辑输出 1-9 | 168 | 176-184 |

### P126 扰动记录映射

**模拟通道数：6**

| 通道 | 信号 |
|------|------|
| 0 | Ia 电流（L1 相） |
| 1 | Ib 电流（L2 相） |
| 2 | Ic 电流（L3 相） |
| 3 | IN 电流（接地） |
| 4 | Uc/U0 电压 |
| 5 | 频率 |

**P126 ASDU 29 标签标识符（25 个）：**

| 标签号 | 描述 | FUN | INF |
|--------|------|-----|-----|
| 1 | 通用启动 | 160 | 84 |
| 2 | 通用跳闸 | 160 | 68 |
| 3 | CB 故障 | 160 | 85 |
| 4 | tI> | 160 | 90 |
| 5 | tI>> | 160 | 92 |
| 6 | tIN>（接地） | 160 | 92 |
| 7 | tIN>>（接地） | 160 | 93 |
| 8 | PN> | 168 | 86 |
| 9 | PN>> | 168 | 87 |
| 10-16 | 逻辑输入 1-7 | 168 | 160-166 |
| 17-25 | 逻辑输出 1-9 | 168 | 176-184 |

### P125 扰动记录映射

**模拟通道数：3**

| 通道 | 信号 |
|------|------|
| 0 | IN 电流（接地） |
| 1 | U0 电压 |
| 2 | 频率 |

**P125 ASDU 29 标签标识符（17 个）：**

| 标签号 | 描述 | FUN | INF |
|--------|------|-----|-----|
| 1 | 通用启动 | 160 | 84 |
| 2 | 通用跳闸 | 160 | 68 |
| 3 | tIN>（接地） | 160 | 92 |
| 4 | tIN>>（接地） | 160 | 93 |
| 5 | PN> | 168 | 86 |
| 6 | PN>> | 168 | 87 |
| 7-10 | 逻辑输入 1-4 | 168 | 160-163 |
| 11-17 | 逻辑输出 1-7 | 168 | 176-182 |

## 故障数据记录提取（1.8）

故障数据通过 ASDU 4 消息上传，包含 IEEE 32 位浮点格式的值，在扰动记录上传结束时、记录确认前发送。

**故障数据字段：**

| 描述 | FUN | INF | 单位 |
|------|-----|-----|------|
| 故障编号 | 243 | 1 | - |
| 激活组（F55, 1-8） | 243 | 2 | - |
| 相起源（F90） | 243 | 3 | - |
| 故障代码（F61） | 243 | 4 | - |
| 测量单位 | 243 | 5 | 见下方格式 |
| 故障幅值 | 243 | 6 | - |
| 故障 Ia 幅值 | 243 | 7 | A |
| 故障 Ib 幅值 | 243 | 8 | A |
| 故障 Ic 幅值 | 243 | 9 | A |
| 故障 Ie 幅值 | 243 | 10 | A |
| 故障 Va 幅值 | 243 | 11 | V |
| 故障 Vb 幅值 | 243 | 12 | V |
| 故障 Vc 幅值 | 243 | 13 | V |
| 故障 Ue 幅值 | 243 | 14 | V |
| 故障 Ia ^ Ubc 角度 | 243 | 15 | 度（0-360） |
| 故障 Ib ^ Uca 角度 | 243 | 16 | 度（0-360） |
| 故障 Ic ^ Uab 角度 | 243 | 17 | 度（0-360） |
| 故障 Ie ^ Ue 角度 | 243 | 18 | 度（0-360） |

**测量单位格式：**
- 0 = 无
- 1 = V
- 2 = A
- 3 = W（有功或无功功率）
- 4 = W（Pe 功率）

## DNP 3.0 协议

### 文档目的（1.1）

本文档描述 P12y MiCOM 继电器中[[DNP 3.0]]协议的具体实现。P12y 使用 Triangle MicroWorks, Inc. DNP 3.0 从站源代码库版本 2.18。

该实现完全符合 DNP 3.0 子集定义 Level 2，包含许多 Level 3 特性，部分功能超越 Level 3。

### DNP V3.00 设备配置文件（1.2）

| 参数 | 值 |
|------|-----|
| 供应商 | Schneider Electric |
| 设备名称 | SERIAL 20 平台，使用 Triangle MicroWorks, Inc. DNP 3.0 从站源代码库版本 2.18 |
| 最高 DNP Level | 请求：Level 2，响应：Level 2 |
| 设备功能 | 从站 |
| 最大数据链路帧大小 | 发送：292 字节，接收：292 字节 |
| 最大应用片段大小 | 发送：2048 字节，接收：2048 字节 |
| 数据链路重试 | 无/可配置 |
| 应用层重试 | 可配置 |

**关键超时参数：**
- 二进制输入变化扫描周期：5ms
- 模拟输入变化扫描周期：1s

### 实现表（1.3）

**支持的对象、功能码和限定符：**

| 对象 | 变体 | 描述 | 请求功能码 | 响应功能码 |
|------|------|------|-----------|-----------|
| 1 | 0/1/2 | 二进制输入 | 1（读取） | 129（响应） |
| 2 | 0/1/2 | 二进制输入变化 | 1（读取） | 129（响应） |
| 10 | 0/2 | 二进制输出状态 | 1（读取） | 129（响应） |
| 12 | 1 | 控制继电器输出块 | 3/4/5/6 | 129（响应） |
| 20 | 0/1/2/5/6 | 二进制计数器 | 1/7/8/9/10 | 129（响应） |
| 21 | 0/1/2/9/10 | 冻结计数器 | 1（读取） | 129（响应） |
| 30 | 0/1/2/3/4 | 模拟输入 | 1（读取） | 129（响应） |
| 32 | 0/1/2/3/4 | 模拟变化事件 | 1（读取） | 129（响应） |
| 50 | 0/1 | 时间和日期 | 1/2（读取/写入） | 129（响应） |
| 60 | 0/1/2/3/4 | Class 0/1/2/3 数据 | 1（读取） | 129 |
| 80 | 1 | 内部指示 | 2（写入） | - |

**注意：**
- 默认变体：变体 0 请求时响应的变体
- 静态对象请求限定符 00/01/06/07/08 响应限定符 00 或 01
- 静态对象请求限定符 17 或 28 响应限定符 17 或 28
- 变化事件对象始终响应限定符 17 或 28
- P12y 冷重启实现为热重启（不重启可执行文件，仅重启 DNP 进程）

### 点列表（1.4）

#### 二进制输入点（1.4.1）

所有二进制输入状态点包含在 Class 0 轮询中。

**静态对象编号：** 1
**变化事件对象编号：** 2
**请求功能码：** 1（读取）
**静态变体（变体 0 请求时）：** 1（无状态二进制输入）
**变化事件变体（变体 0 请求时）：** P125 为 1，P126 和 P127 为 2（带时间二进制输入变化）

**二进制输入点表（部分）：**

| P125 索引 | P126 索引 | P127 索引 | 名称/描述 | 初始值 | 变化事件 Class |
|-----------|-----------|-----------|-----------|--------|---------------|
| 0 | 0 | 0 | 输出继电器 1（跳闸） | 0 | 1 |
| 1 | 1 | 1 | 输出继电器 2 | 0 | 2 |
| 2 | 2 | 2 | 输出继电器 3 | 0 | 2 |
| 3 | 3 | 3 | 输出继电器 4 | 0 | 2 |
| 4 | 4 | 4 | 输出继电器 0（看门狗） | 0 | 2 |
| 5 | 5 | 5 | 输出继电器 5 | 0 | 2 |
| 6 | 6 | 6 | 输出继电器 6 | 0 | 2 |
| - | 7 | 7 | 输出继电器 7 | 0 | 2 |
| - | 8 | 8 | 输出继电器 8 | 0 | 2 |
| 7 | 9 | 9 | 光隔离器 1 | 0 | 2 |
| 8 | 10 | 10 | 光隔离器 2 | 0 | 2 |
| 9 | 11 | 11 | 光隔离器 3 | 0 | 2 |
| 10 | 12 | 12 | 光隔离器 4 | 0 | 2 |
| - | 13 | 13 | 光隔离器 5 | 0 | 2 |
| - | 14 | 14 | 光隔离器 6 | 0 | 2 |
| - | 15 | 15 | 光隔离器 7 | 0 | 2 |
| - | 16 | 16 | 相过流 1 段启动 | 0 | 1 |
| - | 17 | 17 | 相过流 1 段跳闸 | 0 | 1 |
| - | 18 | 18 | 相过流 2 段启动 | 0 | 1 |
| - | 19 | 19 | 相过流 2 段跳闸 | 0 | 1 |
| - | 20 | 20 | 相过流 3 段启动 | 0 | 1 |
| - | 21 | 21 | 相过流 3 段跳闸 | 0 | 1 |
| 11 | 22 | 22 | 接地过流 1 段启动 | 0 | 1 |
| 12 | 23 | 23 | 接地过流 1 段跳闸 | 0 | 1 |
| 13 | 24 | 24 | 接地过流 2 段启动 | 0 | 1 |
| 14 | 25 | 25 | 接地过流 2 段跳闸 | 0 | 1 |
| 15 | 26 | 26 | 接地过流 3 段启动 | 0 | 1 |
| 16 | 27 | 27 | 接地过流 3 段跳闸 | 0 | 1 |
| - | 28 | 28 | I min 启动 | 0 | 1 |
| - | 29 | 29 | tImin 跳闸 | 0 | 1 |
| - | 30 | 30 | I2> 启动 | 0 | 1 |
| - | 31 | 31 | tI2> 跳闸 | 0 | 1 |
| - | 32 | 32 | I2>> 启动 | 0 | 1 |
| - | 33 | 33 | tI2>> 跳闸 | 0 | 1 |
| - | 34 | 34 | I2>>> 启动 | 0 | 1 |
| - | 35 | 35 | tI2>>> 跳闸 | 0 | 1 |
| - | - | 36 | U< 启动 | 0 | 1 |
| - | - | 37 | tU< 跳闸 | 0 | 1 |
| - | - | 38 | U<< 启动 | 0 | 1 |
| - | - | 39 | tU<< 跳闸 | 0 | 1 |
| - | - | 40 | U> 启动 | 0 | 1 |
| - | - | 41 | tU> 跳闸 | 0 | 1 |
| - | - | 42 | U>> 启动 | 0 | 1 |
| - | - | 43 | tU>> 跳闸 | 0 | 1 |
| 17 | 36 | 44 | UN>>> 启动 | 0 | 1 |
| 18 | 37 | 45 | tUN>>> 跳闸 | 0 | 1 |
| 19 | 38 | 46 | PN> 启动 | 0 | 1 |
| 20 | 39 | 47 | PN> 跳闸 | 0 | 1 |
| 21 | 40 | 48 | PN>> 启动 | 0 | 1 |
| 22 | 41 | 49 | PN>> 跳闸 | 0 | 1 |
| - | 42 | 50 | 热保护启动 | 0 | 1 |
| - | 43 | 51 | 热保护跳闸 | 0 | 1 |
| 23 | 44 | 52 | Taux1 | 0 | 1 |
| 24 | 45 | 53 | Taux2 | 0 | 1 |
| 25 | 46 | 54 | Taux3 | 0 | 1 |
| 26 | 47 | 55 | Taux4 | 0 | 1 |
| - | 48 | 56 | 逻辑方程 A | 0 | 1 |

# 1.4 DNP3 协议数据点定义

## 1.4.1 二进制输入点 (Binary Input Points)

二进制输入点用于监测保护继电器的各种状态和告警信号。每个点具有初始状态值（0或1）和数据类型定义。

### 二进制输入点映射表

| 序号 | P126 索引 | P127 索引 | 名称/描述 | 初始状态值 | 数据类型 |
|------|-----------|-----------|-----------|------------|----------|
| | 49 | 57 | Logical Equation A trip | 0 | 1 |
| | 50 | 58 | Logical Equation B trip | 0 | 1 |
| | 51 | 59 | Logical Equation C trip | 0 | 1 |
| | 52 | 60 | Broken conductor | 0 | 1 |
| | 53 | 61 | cb failure | 0 | 1 |
| | 54 | 62 | Number of cb operation | 0 | 1 |
| | 55 | 63 | Cb operation time alarm | 0 | 1 |
| | 56 | 64 | sa2n | 0 | 1 |
| | 57 | 65 | trip circuit alarm | 0 | 1 |
| | 58 | 66 | cb close time alarm | 0 | 1 |
| | 59 | 67 | Internally locked autoreclosure | 0 | 1 |
| | 60 | 68 | Successful autoreclosure | 0 | 1 |
| | 61 | 69 | In Progress autoreclosure | 0 | 1 |
| | 62 | 70 | Final trip (autoreclosure) | 0 | 1 |
| | 63 | 71 | Fault Configuration of autoreclosure | 0 | 3 |
| | 64 | 72 | logic Selectivity 1 | 0 | 1 |
| | 65 | 73 | logic Selectivity 2 | 0 | 1 |
| 27 | 66 | 74 | Blocking logic 1 | 0 | 1 |
| | 67 | 75 | Blocking logic 2 | 0 | 1 |
| | 68 | 76 | 52a | 0 | 1 |
| | 69 | 77 | 52b | 0 | 1 |
| | 70 | 78 | Lack of SF6 | 0 | 1 |
| | 71 | 79 | Cold load Pick up | 0 | 1 |
| | 72 | 80 | Start tBF | 0 | 1 |
| | 73 | 81 | Trip SOTF | 0 | 1 |
| | 74 | 82 | Manual Close | 0 | 1 |
| | 75 | 83 | Local Mode | 0 | 1 |
| | | 84 | I>> blocked (VCTRLI) | 0 | 1 |
| | | 85 | I>> blocked (VCTRLI) | 0 | 1 |
| | | 86 | VTS | 0 | 1 |
| | | 87 | Start V2> | 0 | 1 |
| | | 88 | Start V2>> | 0 | 1 |
| 28 | 76 | 89 | De latching by a logical input | 0 | 1 |
| 29 | 77 | 90 | De latching of the Tripping output relay by remote order | 0 | 1 |
| 30 | 78 | 92 | Closing order by remote order | 0 | 1 |
| 31 | 79 | 92 | Tripping order by remote order | 0 | 1 |
| | 80 | 93 | Thermal Resetting by communication | 0 | 1 |
| 32 | 81 | 94 | Shifting to maintenance mode (remote order) | 0 | 1 |
| 33 | 82 | 95 | Major material Alarms | 0 | 1 |
| 34 | 83 | 96 | Minor material Alarms | 0 | 1 |
| | 84 | 97 | Phase overcurrent stage 1 trip alarm (latched) | 0 | 3 |
| | 85 | 98 | Phase overcurrent stage 2 trip alarm (latched) | 0 | 3 |
| | 86 | 99 | Phase overcurrent stage 3 trip alarm (latched) | 0 | 3 |
| 35 | 87 | 100 | Earth overcurrent stage 1 trip alarm (latched) | 0 | 3 |
| 36 | 88 | 101 | Earth overcurrent stage 2 trip alarm (latched) | 0 | 3 |
| 37 | 89 | 102 | Earth overcurrent stage 3 trip alarm (latched) | 0 | 3 |
| | 90 | 103 | tI< alarm (latched) | 0 | 3 |
| | 92 | 104 | tI2> alarm (latched) | 0 | 3 |
| | 92 | 105 | tI2>> alarm (latched) | 0 | 3 |
| | 93 | 106 | tI2>>> alarm (latched) | 0 | 3 |
| | | 107 | tU< alarm (latched) | 0 | 3 |
| | | 108 | tU<< alarm (latched) | 0 | 3 |
| | | 109 | tU> alarm (latched) | 0 | 3 |
| | | 110 | tU>> alarm (latched) | 0 | 3 |
| 38 | 94 | 111 | tUN>>> alarm (latched) | 0 | 3 |
| 39 | 95 | 112 | PN> alarm (latched) | 0 | 3 |
| 40 | 96 | 113 | PN>> alarm (latched) | 0 | 3 |
| | 97 | 114 | Thermal start alarm (latched) | 0 | 3 |
| | 98 | 115 | Thermal trip alarm (latched) | 0 | 3 |
| 41 | 99 | 116 | Taux1 alarm (latched) | 0 | 3 |
| 42 | 100 | 117 | Taux2 alarm (latched) | 0 | 3 |
| 43 | 101 | 118 | Taux3 alarm (if latched by Trip) | 0 | 3 |
| 44 | 102 | 119 | Taux4 alarm (if latched by Trip) | 0 | 3 |
| | 103 | 120 | Logical Equation A alarm (latched) | 0 | 3 |
| | 104 | 121 | Logical Equation B alarm (latched) | 0 | 3 |
| | 105 | 122 | Logical Equation C alarm (latched) | 0 | 3 |
| | 106 | 123 | Logical Equation D alarm (latched) | 0 | 3 |
| | 107 | 124 | Broken conductor alarm (latched) | 0 | 3 |
| | 108 | 125 | cb failure alarm (latched) | 0 | 3 |
| | 109 | 126 | trip circuit alarm(latched) | 0 | 3 |
| 45 | 110 | 127 | Latching of Relay | 0 | 2 |
| | 111 | 128 | Logical Equation E trip | 0 | 1 |
| | 112 | 129 | Logical Equation F trip | 0 | 1 |
| | 113 | 130 | Logical Equation G trip | 0 | 1 |
| | 114 | 131 | Logical Equation H trip | 0 | 1 |
| | | 132 | Start P> | 0 | 1 |
| | | 133 | Start P>> | 0 | 1 |
| | | 134 | Trip P> | 0 | 1 |
| | | 135 | Trip P>> | 0 | 1 |
| | | 136 | Blocking Inrush | 0 | 1 |
| | | 137 | Start F1 | 0 | 1 |
| | | 138 | Start F2 | 0 | 1 |
| | | 139 | Start F3 | 0 | 1 |
| | | 140 | Start F4 | 0 | 1 |
| | | 141 | Start F5 | 0 | 1 |
| | | 142 | Start F6 | 0 | 1 |
| | | 143 | Trip F1 | 0 | 1 |
| | | 144 | Trip F2 | 0 | 1 |
| | | 145 | Trip F3 | 0 | 1 |
| | | 146 | Trip F4 | 0 | 1 |
| | | 147 | Trip F5 | 0 | 1 |
| | | 148 | Trip F6 | 0 | 1 |
| | | 149 | Non measured Frequency | 0 | 1 |
| | 115 | 150 | Logical Equation E alarm (latched) | 0 | 3 |
| | 116 | 151 | Logical Equation F alarm (latched) | 0 | 3 |
| | 117 | 152 | Logical Equation G alarm (latched) | 0 | 3 |
| | 118 | 153 | Logical Equation H alarm (latched) | 0 | 3 |
| | | 154 | Trip P> alarm (latched) | 0 | 3 |
| | | 155 | Trip P>> alarm (latched) | 0 | 3 |
| | | 156 | Trip F1 alarm (latched) | 0 | 3 |
| | | 157 | Trip F2 alarm (latched) | 0 | 3 |
| | | 158 | Trip F3 alarm (latched) | 0 | 3 |
| | | 159 | Trip F4 alarm (latched) | 0 | 3 |
| | | 160 | Trip F5 alarm (latched) | 0 | 3 |
| | | 161 | Trip F6 alarm (latched) | 0 | 3 |
| | | 162 | Opto isolator 8 (optional board) | 0 | 2 |
| | | 163 | Opto isolator 9 (optional board) | 0 | 2 |
| | | 164 | Opto isolator 10 (optional board) | 0 | 2 |
| | | 165 | Opto isolator 11 (optional board) | 0 | 2 |
| | | 166 | Opto isolator 12 (optional board) | 0 | 2 |
| | 119 | 167 | Taux5 | 0 | 1 |
| | 120 | 168 | Taux6 | 0 | 1 |
| | 121 | 169 | Taux7 | 0 | 1 |
| | | 170 | Taux8 | 0 | 1 |
| | | 171 | Taux9 | 0 | 1 |
| | | 172 | Taux10 | 0 | 1 |
| | | 173 | Taux11 | 0 | 1 |
| | | 174 | Taux12 | 0 | 1 |
| | 122 | 175 | Taux5 alarm (if latched by Trip) | 0 | 3 |
| | 123 | 176 | Taux6 alarm (if latched by Trip) | 0 | 3 |
| | 124 | 177 | Taux7 alarm (if latched by Trip) | 0 | 3 |
| | | 178 | Taux8 alarm (if latched by Trip) (optional board) | 0 | 3 |
| | | 179 | Taux9 alarm (if latched by Trip) (optional board) | 0 | 3 |
| | | 180 | Taux10 alarm (if latched by Trip) (optional board) | 0 | 3 |
| | | 181 | Taux11 alarm (if latched by Trip) (optional board) | 0 | 3 |
| | | 182 | Taux12 alarm (if latched by Trip) (optional board) | 0 | 3 |
| | | 183 | Earth overcurrent stage 4 start (IN>>>) | 0 | 1 |
| | | 184 | Earth overcurrent stage 4 trip (tIN>>>) | 0 | 1 |
| | | 185 | Earth overcurrent stage 4 trip alarm (latched) | 0 | 3 |
| | 125 | 186 | Externally locked autoreclosure | 0 | 1 |
| | | 187 | Start P< | 0 | 1 |
| | | 188 | Start P<< | 0 | 1 |
| | | 189 | Start Q> | 0 | 1 |
| | | 190 | Start Q>> | 0 | 1 |
| | | 191 | Start Q< | 0 | 1 |
| | | 192 | Start Q<< | 0 | 1 |
| | | 193 | Trip P< | 0 | 1 |
| | | 194 | Trip P<< | 0 | 1 |
| | | 195 | Trip Q> | 0 | 1 |
| | | 196 | Trip Q>> | 0 | 1 |
| | | 197 | Trip Q< | 0 | 1 |
| | | 198 | Trip Q<< | 0 | 1 |
| | | 199 | Trip P< alarm (latched) | 0 | 3 |
| | | 200 | Trip P<< alarm (latched) | 0 | 3 |
| | | 201 | Trip Q> alarm (latched) | 0 | 3 |
| | | 202 | Trip Q>> alarm (latched) | 0 | 3 |
| | | 203 | Trip Q< alarm (latched) | 0 | 3 |
| | | 204 | Trip Q<< alarm (latched) | 0 | 3 |
| | | 205 | Trip dFdT1 | 0 | 1 |
| | | 206 | Trip dFdT2 | 0 | 1 |
| | | 207 | Trip dFdT3 | 0 | 1 |
| | | 208 | Trip dFdT4 | 0 | 1 |
| | | 209 | Trip dFdT5 | 0 | 1 |
| | | 210 | Trip dFdT6 | 0 | 1 |
| | | 211 | Trip dFdT1 alarm (latched) | 0 | 3 |
| | | 212 | Trip dFdT2 alarm (latched) | 0 | 3 |
| | | 213 | Trip dFdT3 alarm (latched) | 0 | 3 |
| | | 214 | Trip dFdT4 alarm (latched) | 0 | 3 |
| | | 215 | Trip dFdT5 alarm (latched) | 0 | 3 |
| | | 216 | Trip dFdT6 alarm (latched) | 0 | 3 |
| | | 217 | CTS | 0 | 1 |

---

## 1.4.2 二进制输出状态点与控制继电器输出块 (Binary Output Status Points and Control Relay Output Blocks)

二进制输出状态点（对象10）和控制继电器输出块（对象12）用于远程控制和状态指示。二进制输出状态点不包含在class 0轮询中。

### 协议支持

| 参数 | 值 |
|------|-----|
| 对象编号 | 10（二进制输出状态）/ 12（控制继电器输出块） |
| 支持的功能码 | 1（读取），3（选择），4（操作），5（直接操作），6（直接操作无确认） |
| 默认变体（变体0请求时） | 2（二进制输出状态） |

### 控制点映射表

| P125 索引 | P126 索引 | P127 索引 | 名称/描述 | 初始状态值 | 支持的控制继电器输出块字段 |
|-----------|-----------|-----------|-----------|------------|--------------------------|
| 0 | 0 | 0 | De Latch of relays | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| 1 | 1 | 1 | Acknowledgement of the 1st alarm | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| 2 | 2 | 2 | Acknowledgement of all the alarms | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| 3 | 3 | 3 | Remote control Tripping | 0 | Unpaired Pulse On, Paired Trip/Pulse On |
| 4 | 4 | 4 | Remote control Closing | 0 | Unpaired Pulse On, Paired Close/Pulse On |
| 5 | 5 | 5 | Change of Active Group | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 6 | 6 | Thermal State Resetting | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 7 | 7 | Average and Max rms values resetting | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 8 | 8 | Counters initialization of the autoreclosure | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 9 | 9 | Initialization of rolling demand (average) | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 10 | 10 | Initialization of Maximum | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| 6 | 11 | 11 | Reinitialization of I0 harmonic calculation | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | | 12 | Reinitialization of Energy counters | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 12 | 13 | Re initialization of autoreclosure | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 13 | 14 | CB operation number reset | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 14 | 15 | SA2n reset | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 15 | 16 | Com1 order | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 16 | 17 | Com2 order | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 17 | 18 | Com3 order | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 18 | 19 | Com4 order | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | 19 | 20 | General reset | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | | 21 | Group 1 select | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | | 22 | Group 2 select | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | | 23 | Group 3 select | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | | 24 | Group 4 select | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | | 25 | Group 5 select | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | | 26 | Group 6 select | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | | 27 | Group 7 select | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |
| | | 28 | Group 8 select | 0 | Unpaired Pulse On, Paired Trip/Pulse On, Paired Close/Pulse On |

---

## 1.4.3 计数器 (Counters)

计数器包括二进制计数器（对象20）和冻结计数器（对象21）。当对二进制计数器执行冻结功能时，冻结值可在对应的冻结计数器中获取。二进制计数器和冻结计数器不包含在class 0轮询中。P125型号不支持二进制计数器和冻结计数器。

### 计数器协议支持

| 参数 | 二进制计数器 | 冻结计数器 |
|------|-------------|------------|
| 静态对象编号 | 20 | 21 |
| 变化事件对象编号 | 不支持 | 不支持 |
| 支持的功能码 | 1（读取），7（冻结），8（冻结无确认），9（冻结并清除），10（冻结并清除无确认） | 1（读取） |
| 变体0请求时的静态变体 | 5（32位二进制计数器无标志） | 9（32位冻结二进制无标志） |

### 计数器点映射表

| P126 索引 | P127 索引 | 名称/描述 | 数据类型 |
|-----------|-----------|-----------|----------|
| 0 | 0 | Max RMS current phase A (A/100) | D1 |
| 1 | 1 | Max RMS current phase B (A/100) | D1 |
| 2 | 2 | Max RMS current phase C (A/100) | D1 |
| 3 | 3 | Average RMS current phase A (A/100) | D1 |
| 4 | 4 | Average RMS current phase B (A/100) | D1 |
| 5 | 5 | Average RMS current phase C (A/100) | D1 |
| 6 | 6 | CB operation number | D2 |
| 7 | 7 | sa2n ia | D3 |
| 8 | 8 | sa2n ib | D3 |
| 9 | 9 | sa2n ic | D3 |
| 10 | 10 | Total number of autoreclosure cycle | D2 |
| 11 | 11 | Number of cycles 1 | D2 |
| 12 | 12 | Number of cycles 2 | D2 |
| 13 | 13 | Number of cycles 3 | D2 |
| 14 | 14 | Number of cycles 4 | D2 |
| 15 | 15 | Definitive Tripping number | D2 |
| 16 | 16 | Number of closing order | D2 |
| 17 | 17 | Rolling demand(average) RMS phase A (A/100) | D1 |
| 18 | 18 | Rolling demand(average) RMS phase B (A/100) | D1 |
| 19 | 19 | Rolling demand(average) RMS phase C (A/100) | D1 |
| 20 | 20 | Maximum RMS phase A (after a new initialization) (A/100) | D1 |
| 21 | 21 | Maximum RMS phase B (after a new initialization) (A/100) | D1 |
| 22 | 22 | Maximum RMS phase C (after a new initialization) (A/100) | D1 |
| | 23 | Positive active energy (kWh/100) | D1 |
| | 24 | Negative active energy (kWh/100) | D1 |
| | 25 | Positive reactive energy (kVARh/100) | D1 |
| | 26 | Negative reactive energy (kVARh/100) | D1 |
| | 27 | Max RMS voltage phase A (V/100) | D1 |
| | 28 | Max RMS voltage phase B (V/100) | D1 |
| | 29 | Max RMS voltage phase C (V/100) | D1 |
| | 30 | Average RMS voltage phase A (V/100) | D1 |
| | 31 | Average RMS voltage phase B (V/100) | D1 |
| | 32 | Average RMS voltage phase C (V/100) | D1 |
| | 33 | Apparent energy (kVAh/100) | D1 |

---

## 1.4.4 模拟量输入 (Analog Inputs)

模拟量输入（对象30）用于监测各种电气参数。16位和32位模拟量输入、模拟量输出控制块和模拟量输出状态通过DNP作为有符号数传输。即使对于不能为负值的模拟量输入点，最大正数表示为32767。

### 换算要点摘要

- **比例表示**：每个点的"Scaling and Units"列表示传输值32767对应的物理量值
- **有符号数**：所有模拟量通过DNP作为有符号数传输，最大正数表示为32767
- **变化事件扫描率**：固定为1秒
- **有效范围**：各点有效范围不同，详见下表

### 模拟量输入协议支持

| 参数 | 值 |
|------|-----|
| 静态对象编号 | 30 |
| 变化事件对象编号 | 32 |
| 支持的功能码 | 1（读取） |
| 变体0请求时的静态变体 | 1（32位模拟量输入） |
| 变体0请求时的变化事件变体 | 1（32位模拟量变化事件无时间戳） |
| 变化事件扫描率 | 固定为1秒 |

### 模拟量输入点映射表

| P125 索引 | P126 索引 | P127 索引 | 名称/描述 | 初始值 | 比例和单位（32767的表示） | 有效范围 | 变化事件死区 | 初始变化事件类别 |
|-----------|-----------|-----------|-----------|--------|--------------------------|----------|-------------|-----------------|
| 0 | 0 | 0 | Active Group | 1 | 32767 | 1 à 2 | 1 | 1 |
| | 1 | 1 | Magnitude IA | 0 | 40 In | 0 to 40 In | 0.02 In | 3 |
| | 2 | 2 | Magnitude IB | 0 | 40 In | 0 to 40 In | 0.02 In | 3 |
| | 3 | 3 | Magnitude IC | 0 | 40 In | 0 to 40 In | 0.02 In | 3 |
| 1 | 4 | 4 | Magnitude IN | 0 | 40 IEn (低灵敏度) / 8 IEn (中灵敏度) / 1 IEn (高灵敏度) | 0 to 40 IEn | 0.02 IEn (低) / 0.004 IEn (中) / 0.0008 IEn (高) | 3 |
| | 5 | 5 | rms IA | 0A | 327.67A | 0 to 40000000 A/100 | 2% | 3 |
| | 6 | 6 | rms IB | 0A | 327.67A | 0 to 40000000 A/100 | 2% | 3 |
| | 7 | 7 | rms IC | 0A | 327.67A | 0 to 40000000 A/100 | 2% | 3 |
| 2 | 8 | 8 | rms IN | 0A | 327.67A | 0 to 40000000 A/100 | 2% | 3 |
| | | 9 | rms VA | 0V | 327.67V | 0 to 50000000 V/100 | 2% | 3 |
| | | 10 | rms VB | 0V | 327.67V | 0 to 50000000 V/100 | 2% | 3 |
| | | 11 | rms VC | 0V | 327.67V | 0 to 50000000 V/100 | 2% | 3 |
| 3 | 9 | 12 | rms VN | 0V | 327.67V | 0 to 500000000 V/100 | 2% | 3 |
| | | 13 | Magnitude VA | 0 | 260V (G1*) / 960V (G2*) | 0 to 260V / 0 to 960V | 0.5V / 2V | 3 |
| | | 14 | Magnitude VB | 0 | 260V (G1*) / 960V (G2*) | 0 to 260V / 0 to 960V | 0.5V / 2V | 3 |
| | | 15 | Magnitude VC | 0 | 260V (G1*) / 960V (G2*) | 0 to 260V / 0 to 960V | 0.5V / 2V | 3 |
| 4 | 10 | 16 | Magnitude VN | 0 | 260V (G1*) / 960V (G2*) | 0 to 260V / 0 to 960V | 0.5V / 2V | 3 |
| | 11 | 17 | Thermal State | 0% | 32767% | 0 to 65535 | 10 | 3 |
| 5 | 12 | 18 | Frequency | 0 | 327.67 Hz | 45Hz to 65Hz (99.99 Hz = ERROR) | 1Hz | 3 |
| | 13 | 19 | Magnitude I2 | 0 | 40 In | 0 to 40 In | 0.1 In | 3 |
| | 14 | 20 | Magnitude I1 | 0 | 40 In | 0 to 40 In | 0.1 In | 3 |
| | | 21 | Magnitude V2 | 0 | 260V (G1*) / 960V (G2*) | 0 to 260V / 0 to 960V | 0.5V / 2V | 3 |
| | | 22 | Magnitude V1 | 0 | 260V (G1*) / 960V (G2*) | 0 to 260V / 0 to 960V | 0.5V / 2V | 3 |
| | | 23 | RMS active 3-phase power | 0 | 327.67kW | -9.999E8 to 9.999E8 kW/100 | 2% | 3 |
| | | 24 | RMS reactive 3-phase power | 0 | 327.67kVAr | -9.999E8 to 9.999E8 kVAr/100 | 2% | 3 |
| 6 | 15 | 25 | Harmonic power Pe | 0 | 327.67 W | -9.999E8 to 9.999E8 W/100 | 2% | 3 |
| 7 | 16 | 26 | Harmonic power IeCos | 0 | 327.67 A | -9.999E8 to 9.999E8 A/100 | 2% | 3 |
| 8 | 17 | 27 | Angle Ie^Ue | 0 | 32767 | 0 to 360° | 1° | 3 |
| | | 28 | 3-phase CosPhi | 0 | | -100 to 100 (1/100) | 2 | 3 |
| | 18 | 29 | Tripping Time | 0 | 327.67s | 0 to 10.00s | 10 ms | 3 |
| | 19 | 30 | Closing Time | 0 | 327.67s | 0 to 10.00s | 10 ms | 3 |
| | 20 | 31 | Fault number | 0 | 32767 | 0 to 65535 | 1 | 2 |
| | 21 | 32 | group | 0 | 32767 | 1 to 2 | each new fault | 2 |
| | 22 | 33 | Fault phase | 0 | 32767 | 0 to 8 (F1) | each new fault | 2 |
| | 23 | 34 | Fault origin | 0 | 32767 | 0 to 29 (F2) | each new fault | 2 |
| | 24 | 35 | Fault magnitude | 0 | 40 In | 0 to 40 In | each new fault | 2 |
| | 25 | 36 | Fault magnitude IA | 0 | 40 In | 0 to 40 In | each new fault | 2 |
| | 26 | 37 | Fault magnitude IB | 0 | 40 In | 0 to 40 In | each new fault | 2 |
| | 27 | 38 | Fault magnitude IC | 0 | 40 In | 0 to 40 In | each new fault | 2 |
| | 28 | 39 | Fault magnitude IN | 0 | 40 IEn | 0 to 40 IEn | each new fault | 2 |
| | | 40 | Fault magnitude VA | 0 | 260V (G1*) / 960V (G2*) | 0 to 260V / 0 to 960V | each new fault | 2 |
| | | 41 | Fault magnitude VB | 0 | 260V (G1*) / 960V (G2*) | 0 to 260V / 0 to 960V | each new fault | 2 |
| | | 42 | Fault magnitude VC | 0 | 260V (G1*) / 960V (G2*) | 0 to 260V / 0 to 960V | each new fault | 2 |
| | 29 | 43 | Fault magnitude Ue | 0 | 260V (G1*) / 960V (G2*) | 0 to 260V / 0 to 960V | each new fault | 2 |
| | | 44 | Fault angle IA ^ UBC | 0 | 32767 | 0 to 360° | each new fault | 2 |
| | | 45 | Fault angle IB ^ UCA | 0 | 32767 | 0 to 360° | each new fault | 2 |
| | | 46 | Fault angle IC ^ UAB | 0 | 32767 | 0 to 360° | each new fault | 2 |
| | 30 | 47 | Fault angle Ie ^ Ue | 0 | 32767 | 0 to 360° | each new fault | 2 |
| | | 48 | RMS apparent power | 0 | 327.67kVA | -9.999E8 to 9.999E8 kVA/100 | 2% | 3 |
| | 31 | 49 | Angle Ia ^ Ib | 0 | 32767 | 0 to 360° | 1° | 3 |
| | 32 | 50 | Angle Ia ^ Ic | 0 | 32767 | 0 to 360° | 1° | 3 |
| | | 51 | Angle Ia ^ Va Or Angle Ia ^ Uab | 0 | 32767 | 0 to 360° | 1° | 3 |
| | | 52 | Angle Ia ^ Vb Or Angle Ia ^ Ubc | 0 | 32767 | 0 to 360° | 1° | 3 |
| | | 53 | Angle Ia ^ Vc Or Angle Ia ^ Uca | 0 | 32767 | 0 to 360° | 1° | 3 |
| | 33 | 54 | Angle Ia ^ Ue | 0 | 32767 | 0 to 360° | 1° | 3 |

---

## 附录：故障编码格式 (Fault Encoding Format)

### F1：故障相位编码

| 值 | 描述 |
|----|------|
| 0 | None |
| 1 | Phase A |
| 2 | Phase B |
| 4 | Phase C |
| 5 | Phase AC |
| 6 | Phase BC |
| 7 | Phase A B C |
| 8 | Earth |

### F2：故障起源编码

| 值 | 描述 | 值 | 描述 |
|----|------|----|------|
| 0 | Null | 21 | tAux1 |
| 1 | Remote trip | 22 | tAux2 |
| 2 | thermal overload | 23 | tEqu.A |
| 3 | tI> | 24 | tEqu.B |
| 4 | tI>> | 25 | tEqu.C |
| 5 | tI>> | 26 | tEqu.D |
| 6 | tIN> | 27 | tAux3 |
| 7 | tIN>> | 28 | tAux4 |
| 8 | tIN>> | 29 | SOTF |
| 9 | tI< | 30 | tP> |
| 10 | broken conductor | 31 | tP>> |
| 11 | tU< | 32 | tF1 |
| 12 | tU<< | 33 | tF2 |
| 13 | Pe/Iecos> | 34 | tF3 |
| 14 | Pe/Iecos>> | 35 | tF4 |
| 15 | tI2> | 36 | tF5 |
| 16 | tI2>> | 37 | tF6 |
| 17 | tI2>> | 38 | tEqu.E |
| 18 | tU> | 39 | tEqu.F |
| 19 | tU>> | 40 | tEqu.G |
| 20 | tUN>>> | 41 | tEqu.H |

### 电压范围定义

- **G1\***：电压范围 57 - 130 V
- **G2\***：电压范围 220 - 480 V

## 引用来源

- P12Y_EN_M_Fa5_.pdf · 1. INTRODUCTION > 1.1 Purpose of this document
