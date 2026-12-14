# Green Vein · Ableton Live · 赛博绿脉

[English](#english) · [返回项目首页](../README.md)

**请打开 `Green Vein Original.als` 体验原作音色。** 工程由 Live 12.4.16 保存，建议使用同版或更新的 Live Suite，包含 Max for Live。三条原始 WAV 已附在 `Ableton/Samples/Imported/`，解压后保留整个 `Ableton` 文件夹。两个工程使用相同的轨道名和效果器顺序，方便 TouchDesigner 寻址。

## 连接与播放

1. 首次安装时先启动一次 Live，然后退出。在 TouchDesigner 的 `tdAbletonPackage` 组件上打开 **Utilities → Ableton Live Install**，选择 Live 版本，点击 **Install**。详见 [Derivative 安装指南](https://derivative.ca/UserGuide/TDAbleton)。
2. 重新启动 Live，在 MIDI 设置中将一个 **Control Surface** 设为 **TouchDesigner**，该行输入和输出均选 **None**。打开 `Green Vein Original.als`。**播放前调低监听音量，将第 3、4 轨的 Echo 反馈均调至 35%。** 如果提示找不到 Max 设备，到 Live 的 `User Library/Remote Scripts/TouchDesigner/` 里重新定位第 2 轨的 `TDA_Level.amxd` 和主轨的 `TDA_Master.amxd`（显示为 `TD Song`）。
3. 在 TouchDesigner 工程的 `/project1/tdAbletonPackage/tdAbleton` 上开启 **Connect**。若连接失败，检查同机地址 `127.0.0.1` 和下表端口。保留已有的主轨设备，避免重复添加。
4. 在 Live 按 **Tab** 切到编曲视图，从 **1.1.1** 按空格播放。工程以 **107 BPM** 循环 8 小节，约 18 秒。展开第 1 轨组即可看到三个声部。第 3 轨的 Echo 默认旁通，需先确认反馈量已调低，再开启该设备才能听到该轨延迟。

## English

**Start with `Green Vein Original.als` to hear the original sound.** Use Live Suite 12.4.16 or later with Max for Live. Extract the entire folder, including the three original WAV files in `Ableton/Samples/Imported/`. Both Sets keep the track names and device order used by TouchDesigner.

1. Launch Live once, then quit. In TouchDesigner, select `tdAbletonPackage`, choose the Live version under **Utilities → Ableton Live Install**, and click **Install**. See [Derivative’s setup guide](https://derivative.ca/UserGuide/TDAbleton).
2. Restart Live. In MIDI settings, select **TouchDesigner** as a **Control Surface** with both input and output set to **None**. Open `Green Vein Original.als`. **Lower the monitor volume and set Echo feedback on tracks 3 and 4 to 35% before playback.** If Live reports missing Max devices, locate `TDA_Level.amxd` for track 2 and `TDA_Master.amxd` for Main (named `TD Song`) in `User Library/Remote Scripts/TouchDesigner/`.
3. Enable **Connect** on `/project1/tdAbletonPackage/tdAbleton`. If the connection fails, check the local address `127.0.0.1` and ports below. Keep the existing master device.
4. Switch to Arrangement View with **Tab** if needed, select **1.1.1** and press **Space**. Eight bars loop at **107 BPM** for about 18 seconds. Expand the first group to see the three layers. Track 3’s Echo starts bypassed. Check that its feedback is low before enabling it to hear the bass delay.

| 连接 / Connection | UDP |
| --- | ---: |
| TouchDesigner | 58811 |
| Live Remote Script | 58888 |
| Max for Live | 51111 |

## 两个版本的区别 / The two Sets

| 声部 / Layer | `Green Vein Original.als` · WAV in `Samples/Imported/` | `Green Vein Demo.als` · WAV in `Samples/Demo/` |
| --- | --- | --- |
| 2 · 和弦 / Chords | `AU_NTSR_80_synth_chord_loop_down_down_one_more_Cmin.wav` | `Glass - Chords.wav` |
| 3 · 贝斯 / Bass | `AU_NTSR_107_bass_synth_loop_love_disconnection_supermarket_Cmin.wav` | `Pulse - Bass.wav` |
| 4 · 铺底 / Pad | `AU_NTSR_107_synth_pad_loop_love_disconnection_creaky_Cmin.wav` | `Canopy - Pad.wav` |

原版使用作品的原始采样、编曲和效果器。演示版沿用相同的控制映射，另配三条合成音色，第 3、4 轨 Echo 的初始反馈均为 35%。两个工程都用相对路径读取包内 WAV。

The original Set uses the installation’s samples, arrangement and devices. The demo keeps the same control mappings with three alternative synthesized loops. Its Echo feedback starts at 35% on tracks 3 and 4. Both Sets use relative paths to the included WAV files.

> **原版播放前请先调低监听音量及反馈。** 原版保存的第 3、4 轨 Echo 反馈分别为 150% 和约 133%，可能造成回声持续增强。建议先将两轨都调到 35%。
>
> **Before playing the original Set, lower the monitor volume and feedback.** Tracks 3 and 4 retain Echo feedback of 150% and approximately 133%, respectively. Repeats can build up. Start both at 35%.
