# 赛博绿脉 · Green Vein

**[下载完整工程 ZIP](https://github.com/2183868522-collab/Green-Vein/releases/download/v1.1.1/Green-Vein-v1.1.1.zip)** · [English](README.md) · [声音设置](Ableton/README.md) · [接线图](Arduino/Hardware/Green_Vein_Circuit_Connection.svg)

用手电筒照向植物的根、茎、叶，投影里的一棵粒子树随之生长。根部泛起脉冲，茎部伸出带状枝条，叶片逐渐展开。三路光信号同时改变贝斯、和弦与铺底声部。移开光源后，树的各部分以不同的速度消退。

![R13 实际输出，从左到右分别为单独触发根、茎、叶以及三路同时触发](docs/green-vein.png)

## 创作团队与我的分工

我是 **YUXUAN YANG**。《赛博绿脉》由我与 **TIANYI GAO**、**ZHENYU ZHAO** 三人共同创作。作为团队负责人和核心成员，我参与了作品的前期概念构思，负责在 Ableton Live 中进行音频处理与系统集成，让三路光照信号控制各声部的音量和回声反馈。我还在 TouchDesigner 中优化了粒子视觉效果，并参与了装置的现场搭建。

## 方式一 · OSC 简易控制版

1. 完整解压 ZIP。用 TouchDesigner 打开 **[Green Vein - OSC.toe](TouchDesigner/Green%20Vein%20-%20OSC.toe)**。工程使用 **2025.33230** 构建。保持时间轴播放，画面会自动循环演示根、茎、叶。右击 `/project1/out1` 选 **View** 查看，或按 **F1** 进入放映模式，按 **Esc** 返回。只看自动演示时，仅需 TouchDesigner。
2. 手动控制时，Windows 双击 **[Start-OSC.cmd](OSC/Start-OSC.cmd)**。macOS 在解压根目录执行 `python3 OSC/controller.py`。滑块需要带 Tkinter 的 Python 3.8 或以上版本，无需安装其他 Python 包。请在运行 TD 的同一台电脑上启动。
3. 依次点 **Root 根 → Stem 茎 → Leaf 叶**，每档停留约 4 秒，依次叠加主干、茎和叶。点 **Reset 归零** 后单独拖动任意一路，就能观察局部响应。点 **Auto loop 自动循环** 可恢复自动演示。关闭滑块窗口后，TD 保持最后的手动值或自动模式。
4. 声音需要单独开启，见下方「连接 Ableton Live」。同一时间只打开一个 TD 工程。

滑块以约 20 Hz 向本机 `127.0.0.1:9013` 发送 UDP 数据。手动模式的 OSC 地址为 `/cgv/light`，三个浮点数（`,fff`）按根、茎、叶排列，范围 0–1。自动模式发送 `/cgv/auto` 和整数 `1`。`/project1/osc_light` 接收消息，`/project1/sensor_latest` 显示折算后的三路数值，范围 0–100。

**滑块没有反应时**，先确认打开了 OSC 版且时间轴正在播放。查看 `/project1/sensor_status`，`READY` 表示还没收到信号，`OSC` 表示正在接收，`HOLD` 表示停止接收后保持原状态。滑块上的“发送中”只说明本机已发出数据。关闭其他占用 UDP 9013 的实例。如果本机缺少 Python 或 Tkinter，可关闭滑块窗口，在 `/project1/r2_visual_control` 关闭 **Play Auto Demo**，直接拖动三个 **Simulate** 参数。

## 方式二 · 连接传感器版

准备 Arduino Uno R3、USB 数据线、3 个带数字输出的 HW-072 光敏模块和手电筒。可对照 [SVG 接线图](Arduino/Hardware/Green_Vein_Circuit_Connection.svg) 或打开 [Fritzing 接线源文件](Arduino/Hardware/Green_Vein_Circuit_Connection.fzz)。

| 区域 | 模块 DO → Uno | 画面 | Ableton 映射 |
| --- | --- | --- | --- |
| 根与主干 | D2 | 根部脉冲、主干生长 | 第 3 轨贝斯音量 |
| 茎 | D3 | 带状枝条伸展 | 第 2 轨和弦音量、第 3 轨 Echo 反馈 |
| 叶 | D4 | 叶片展开、树冠显现 | 第 4 轨铺底音量及 Echo 反馈 |

1. 在开发板断电时按表接线。三个模块的 VCC 均接 5V，GND 共地。使用 **DO**，AO 留空。
2. 接上 USB。用 Arduino IDE 打开 [tree_aduino.ino](Arduino/tree_aduino/tree_aduino.ino)，选择 **Arduino Uno** 和实际端口后上传。关闭串口监视器及串口绘图器，释放端口。
3. 打开 **[Green Vein - Sensors.toe](TouchDesigner/Green%20Vein%20-%20Sensors.toe)**，选择 `/project1/serial1`。如参数面板隐藏，按 **P** 打开。将 **Port** 改成本机实际端口，确认 **9600 波特、8N1**，再打开 **Active**。工程默认关闭串口，保存的 COM3 仅作占位。
4. 在 `/project1/r2_visual_control` 确认 **Input Source → Live Arduino**、**Live Sensor Type → Digital DO**。逐个照亮传感器，调节模块电位器，使环境光和手电筒照射能触发指示灯切换。`sensor_latest` 对应列应在照亮时趋近 100，遮光时趋近 0。
5. `sensor_status` 出现 **LIVE** 表示数据有效。**WAITING** 表示尚未收到有效数据，**STALE** 表示超过 1 秒未收到有效数据。检查端口、占用情况以及每行是否为三个逗号分隔的数值。拔掉开发板前先停止 Live 播放。

程序启动时发送一次 `Light1,Light2,Light3` 表头，之后每秒约 20 行。数字模块检测明暗，中间值来自平滑过渡。TD 视觉以 50 为阈值。如果亮暗方向相反，可用对应的 **Invert Live** 选项反转画面。要同时反转声音和画面，可调整程序中 `mapLight()` 的高低电平映射并重新上传。

## 连接 Ableton Live

两种控制方式共用这一步。原工程使用 **Live 12 Suite 12.4.16**、Max for Live 和 TDAbleton 2.5.2。软件和 Max 设备需要另装。TD 默认关闭 **Connect**，方便独立预览画面。

1. 按 [Ableton 安装与播放说明](Ableton/README.md) 配置 TDAbleton。打开 **[Green Vein Original.als](Ableton/Green%20Vein%20Original.als)** 即可使用原作的和弦、贝斯与铺底音色。三条原始 WAV 已附在 [Ableton/Samples/Imported](Ableton/Samples/Imported)，请保持目录结构不变。
2. **播放前调低监听音量，并将第 3、4 轨的 Echo 反馈均调至 35%。** 在 `/project1/tdAbletonPackage/tdAbleton` 开启 **Connect**。在 Live 编曲视图定位到 **1.1.1**，按空格播放。展开第 1 轨组，改变光照时观察三个声部的推子。第 3 轨 Echo 默认旁通。
3. 推子不动时检查 Live 的 **TouchDesigner** 控制面板设置。如果 TD 提示找不到目标，在 `abletonTrack`、`abletonTrack2`、`abletonTrack3` 上分别重选第 3、2、4 轨。在 `abletonParameter`、`abletonParameter2` 上分别重选第 3、4 轨的 **Echo → Feedback**。

[Green Vein Demo.als](Ableton/Green%20Vein%20Demo.als) 保留相同的控制方式，使用三条重新合成的循环。两份 TD 工程发送的 Echo 反馈值最高为 75%。详见 [文件清单及反馈初值](Ableton/README.md)。TD 已内嵌运行所需的回调，另附 [Python 源码](TouchDesigner/Source) 便于阅读。

*公开版基于 R13 作品集工程整理。R13 已用 TouchDesigner 实测 OSC 控制和两份 Live 工程。传感器测试使用 Uno 固件仿真输出的串口数据，未接实体传感器。*
