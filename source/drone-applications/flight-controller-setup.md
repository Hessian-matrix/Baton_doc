# 飞控配置

## 按任务配置飞控接收端

| 应用需求 | 融合输出 | 飞控接收端 |
| --- | --- | --- |
| 使用本地位置、姿态和速度 | `fusion_odom` → `ODOMETRY` | ArduPilot EKF3 ExternalNav 或 PX4 EKF2 External Vision |
| 按经纬度导航 | `lla_odom` → `GPS_INPUT` | 支持 MAVLink GPS 的接收端，如 ArduPilot。不要假定 PX4 固件支持该消息 |

接收端只需按任务配置一次。使用 MAVLink GPS 时，Bridge 在 D20 与融合地理位置之间切换数据来源，飞控不需要随之切换 GPS 实例。

## 配置前提

用户必须先完成飞控基础初始化，包括机架、IMU、罗盘、遥控器、飞行模式和失效保护，并确认：

- Lite 与飞控的 TX/RX 交叉连接且可靠共地。
- 飞控对应 UART 配置为 MAVLink2、921600 bps。
- 该 UART 未被其他外设占用，飞控保持未解锁。
- 已导出完整飞控参数，并记录飞控型号、固件版本和 Lite 实际连接的 UART。

Lite 设备名与飞控端口编号没有对应关系。必须按飞控接线图确认实际 UART，再选择对应的 `SERIALn_*` 或 `MAV_x_*` 参数。

## ArduPilot / ArduCopter

### MAVLink 串口

以下以 `SERIAL1` 为例。使用其他 UART 时，应整体替换为对应的 `SERIALn_PROTOCOL` 和 `SERIALn_BAUD`。

| 参数 | 基线值 | 说明 |
| --- | ---: | --- |
| `SERIAL1_PROTOCOL` | `2` | 使用 MAVLink2 |
| `SERIAL1_BAUD` | `921` | 表示 921600 bps |

> 飞控 UART 必须配置为 MAVLink2，不能配置为直连 GPS 或 UBX。

### 默认 GPS_INPUT 接入

该方式使用 D20 的 `GPS_INPUT`，`lla_odom` 连续有效满 5 秒后接管；两者共用同一个 MAVLink GPS 后端。

| 参数 | 基线值 | 说明 |
| --- | ---: | --- |
| `GPS1_TYPE` | `14` | GPS1 使用 MAVLink GPS |
| `GPS2_TYPE` | `0` | 仅在没有第二个 GPS 时禁用 GPS2 |
| `GPS_PRIMARY` | `0` | 单 GPS 配置优先 GPS1 |
| `EK3_ENABLE` | `1` | 启用 EKF3 |
| `AHRS_EKF_TYPE` | `3` | AHRS 使用 EKF3 |
| `EK2_ENABLE` | `0`（参数存在时） | 使用 EKF3 基线 |

GPS 来源组保持 GPS：

| 来源字段 | SRC1 |
| --- | ---: |
| `EK3_SRC1_POSXY` | `3` |
| `EK3_SRC1_POSZ` | `1` |
| `EK3_SRC1_VELXY` | `3` |
| `EK3_SRC1_VELZ` | `3` |
| `EK3_SRC1_YAW` | `1` |

旧版固件可能显示 `GPS_TYPE` 和 `GPS_TYPE2`。参数 `14` 应在当前 Mission Planner 中显示为 MAVLink/MAV；若枚举含义不同，应先核对固件版本。

### fusion_odom 视觉里程计接入

选择 `fusion_odom` 时，Lite 以 `ODOMETRY` 输出外部视觉。没有 RTK 时，`fusion_odom` 仍作为视觉惯性里程计工作。

| 参数 | 基线值 | 说明 |
| --- | ---: | --- |
| `EK3_ENABLE` | `1` | 启用 EKF3 |
| `AHRS_EKF_TYPE` | `3` | AHRS 使用 EKF3 |
| `EK2_ENABLE` | `0`（参数存在时） | 使用 EKF3 基线 |
| `VISO_TYPE` | `1` | 使用 MAVLink 视觉里程计 |
| `VISO_DELAY_MS` | `10`（初始值） | 按飞控日志标定 |
| `EK3_SRC_OPTIONS` | `0` | 使用来源组切换基线 |

`VISO_ORIENT` 必须与实际相机安装和飞控固件约定一致。它与 Web 的“相机安装方向”（`camera_orientation`）不是同一参数，不能直接复制数值。

EKF 来源组基线可将 SRC1 用于 GPS、SRC3 用于视觉：

| 来源字段 | SRC1：GPS | SRC2：未用 | SRC3：视觉 |
| --- | ---: | ---: | ---: |
| `POSXY` | `3` | `0` | `6` |
| `POSZ` | `1` | `1` | `1` |
| `VELXY` | `3` | `0` | `6` |
| `VELZ` | `3` | `0` | `6` |
| `YAW` | `1` | `1` | `6` 或 `1` |

- `SRC3_YAW=6` 使用视觉航向。
- `SRC3_YAW=1` 使用罗盘航向，应选择 Web 中对应的“罗盘航向”模板。

若要把视觉放在 SRC2，应直接选择 Web 中相应模板，不要只修改单个 `EK3_SRCx_*` 参数。

### 遥控器来源切换

选择一个空闲三段通道作为“EKF 来源切换 RC 通道”。应用模板后，对应 `RCx_OPTION` 为 `90`。

| 开关位置 | 典型 PWM | 基线来源 |
| --- | ---: | --- |
| 低挡 | 1000 | SRC1，GPS |
| 中挡 | 1500 | SRC2 |
| 高挡 | 2000 | SRC3，视觉 |

实际来源取决于所选模板。来源切换开关不得与 Stabilize、AltHold、Loiter 等飞行模式开关复用。

### 写入后核对

1. 重启飞控并重新读取完整参数。
2. 在 Web 的“飞控配置”中再次“探测当前配置”。
3. 在未解锁状态下确认飞控已收到对应 GPS 或视觉数据。

不得通过关闭关键解锁检查、伪造定位状态或放宽质量门限来绕过未完成的核对。

## PX4

PX4 当前不使用 Web 的 ArduPilot 模板，应在 QGroundControl 中手动配置。PX4 组合使用 `fusion_odom` 的 `ODOMETRY` 接入外部视觉。

### MAVLink 串口

| 参数族 | 配置要求 | 说明 |
| --- | --- | --- |
| `MAV_x_CONFIG` | 选择 Lite 实际连接的 TELEM/UART | `x` 为所用 MAVLink 实例 |
| `MAV_x_MODE` | 选择适合外部计算机的模式 | 枚举名称随版本变化 |
| `SER_TELn_BAUD` | `921600` | `n` 对应实际 TELEM 端口 |
| MAVLink 版本 | MAVLink2 | 必须与 Lite 设置一致 |

### EKF2 外部视觉

| PX4 参数 | 配置要求 |
| --- | --- |
| `EKF2_EV_CTRL` | 启用任务需要的外部视觉位置、速度和可选航向融合 |
| `EKF2_EV_DELAY` | 按飞控日志标定视觉延迟 |
| `EKF2_EV_POS_X/Y/Z` | 填写视觉传感器相对机体的实测安装偏移 |
| `EKF2_HGT_REF` | 根据任务明确选择高度基准 |

旧版 PX4 可能使用 `EKF2_AID_MASK`。具体参数名和枚举以当前 QGroundControl 显示为准。

PX4 的 GNSS 接入应按其固件实际支持能力配置，不能假定 Lite 默认发送的 `GPS_INPUT` 会被 PX4 原生接收。需要 RTK/GNSS 时，应使用 PX4 自身支持的 GNSS 接收方式，或在确认固件支持后单独验证 MAVLink GPS 输入。

完成配置后，应在 QGroundControl 中确认 External Vision、local position、速度和航向持续更新，并确认估计器实际采用视觉输入。
