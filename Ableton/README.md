# Ableton Live · 赛博绿脉

[English](#english) · [返回项目首页](../README.md)

**首次体验请打开 `CGV Demo.als`。** 工程由 Live 12.4.16 保存，建议使用同版或更新的 Live Suite，包含 Max for Live。解压后保留整个 `Ableton` 文件夹。两个工程使用相同的轨道名和效果器顺序，方便 TouchDesigner 寻址。

## 连接与播放

1. 首次安装时先启动一次 Live，然后退出。在 TouchDesigner 的 `tdAbletonPackage` 组件上打开 **Utilities → Ableton Live Install**，选择 Live 版本，点击 **Install**。详见 [Derivative 安装指南](https://derivative.ca/UserGuide/TDAbleton)。
2. 重新启动 Live，在 MIDI 设置中将一个 **Control Surface** 设为 **TouchDesigner**，该行输入和输出均选 **None**。打开演示工程。如果提示找不到 Max 设备，到 Live 的 `User Library/Remote Scripts/TouchDesigner/` 里重新定位第 2 轨的 `TDA_Level.amxd` 和主轨的 `TDA_Master.amxd`（显示为 `TD Song`）。
3. 在 TouchDesigner 工程的 `/project1/tdAbletonPackage/tdAbleton` 上开启 **Connect**。若连接失败，检查同机地址 `127.0.0.1` 和下表端口。保留已有的主轨设备，避免重复添加。
4. 先调低监听音量。在 Live 按 **Tab** 切到编曲视图，从 **1.1.1** 按空格播放。工程以 **107 BPM** 循环 8 小节，约 18 秒。展开第 1 轨组即可看到三个声部。第 3 轨的 Echo 默认旁通，需先确认反馈量已调低，再开启该设备才能听到该轨延迟。

## English

**Start with `CGV Demo.als`.** Use Live Suite 12.4.16 or later with Max for Live. Extract the entire folder. Both Sets keep the track names and device order used by TouchDesigner.

1. Launch Live once, then quit. In TouchDesigner, select `tdAbletonPackage`, choose the Live version under **Utilities → Ableton Live Install**, and click **Install**. See [Derivative’s setup guide](https://derivative.ca/UserGuide/TDAbleton).
2. Restart Live. In MIDI settings, select **TouchDesigner** as a **Control Surface** with both input and output set to **None**. Open the demo. If Live reports missing Max devices, locate `TDA_Level.amxd` for track 2 and `TDA_Master.amxd` for Main (named `TD Song`) in `User Library/Remote Scripts/TouchDesigner/`.
3. Enable **Connect** on `/project1/tdAbletonPackage/tdAbleton`. If the connection fails, check the local address `127.0.0.1` and ports below. Keep the existing master device.
4. Lower the monitor volume. Switch to Arrangement View with **Tab** if needed, select **1.1.1** and press **Space**. Eight bars loop at **107 BPM** for about 18 seconds. Expand the first group to see the three layers. Track 3’s Echo starts bypassed. Check that its feedback is low before enabling it to hear the bass delay.

| 连接 / Connection | UDP |
| --- | ---: |
| TouchDesigner | 58811 |
| Live Remote Script | 58888 |
| Max for Live | 51111 |

## 两个版本的区别 / The two Sets

| 声部 / Layer | `CGV Demo.als` · WAV in `Samples/Demo/` | `CGV Original.als` · WAV required in `Samples/Imported/` |
| --- | --- | --- |
| 2 · 和弦 / Chords | `Glass - Chords.wav` | `AU_NTSR_80_synth_chord_loop_down_down_one_more_Cmin.wav` |
| 3 · 贝斯 / Bass | `Pulse - Bass.wav` | `AU_NTSR_107_bass_synth_loop_love_disconnection_supermarket_Cmin.wav` |
| 4 · 铺底 / Pad | `Canopy - Pad.wav` | `AU_NTSR_107_synth_pad_loop_love_disconnection_creaky_Cmin.wav` |

演示版为公开体验重新合成了三个声部，第 3、4 轨 Echo 的初始反馈均为 35%。原版保留作品的编曲、效果器及原采样文件名，已改用相对路径。原采样未随包分发。持有授权的用户可创建 `Samples/Imported/`，放入表中对应文件后再打开原版工程。

The demo includes three newly synthesized sounds for exploring the interaction. Echo feedback starts at 35% on tracks 3 and 4. The original Set preserves the arrangement, devices and sample filenames with relative paths. The source loops are excluded. If you have licensed copies, create `Samples/Imported/` and add the files listed above before opening the original Set.

> **原版播放前请先调低监听音量及反馈。** 原版保存的第 3、4 轨 Echo 反馈分别为 150% 和约 133%，可能造成回声持续增强。建议先将两轨都调到 35%。
>
> **Before playing the original Set, lower the monitor volume and feedback.** Tracks 3 and 4 retain Echo feedback of 150% and approximately 133%, respectively. Repeats can build up. Start both at 35%.
