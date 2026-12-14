# Green Vein · 赛博绿脉

**[Download the complete project](https://github.com/2183868522-collab/Green-Vein/releases/download/v1.1.1/Green-Vein-v1.1.1.zip)** · [中文使用说明](README.zh-CN.md) · [Sound setup](Ableton/README.md#english) · [Wiring diagram](Arduino/Hardware/Green_Vein_Circuit_Connection.svg)

Shine a light on the roots, stem or leaves of a plant and a second tree grows in particles. Three light sensors shape the projection and mix three layers of sound. The roots send out a pulse, the stem draws ribbons and the canopy unfolds. Take the light away and each part fades at its own pace.

![R13 render captures showing root, stem and leaf responses in isolation, followed by all three together](docs/green-vein.png)

## Creators and my role

I’m **YUXUAN YANG**. I created Green Vein with **TIANYI GAO** and **ZHENYU ZHAO**. As the leader and the core member of our three-person team, I helped shape the initial concept and handled audio processing and system integration in Ableton Live. I mapped the three light inputs to track volume and echo feedback, refined the particle effects in TouchDesigner, and helped set up the installation on site.

## Try it without hardware

1. Extract the whole ZIP. Open **[Green Vein - OSC.toe](TouchDesigner/Green%20Vein%20-%20OSC.toe)** in TouchDesigner. The project was built with **2025.33230**. With the timeline running, the tree cycles through the three zones. Right-click `/project1/out1` and choose **View**, or press **F1** for Perform Mode and **Esc** to return. This visual preview only needs TouchDesigner.
2. To take control, double-click **[Start-OSC.cmd](OSC/Start-OSC.cmd)** on Windows. On macOS, run `python3 OSC/controller.py` from the extracted folder. The controller uses Python 3.8+ with Tkinter and sends OSC on the same computer. No extra Python packages are needed.
3. Choose **Root → Stem → Leaf**, pausing about four seconds at each step. The presets add one zone at a time. **Reset** sets all three to zero. Try raising just **Leaf** to 100% to isolate the canopy. Choose **Auto loop** for continuous playback. Closing the controller leaves the current setting in place.
4. For sound, follow [Add Ableton Live](#add-ableton-live). Keep just one of the two TouchDesigner projects open at a time.

**Controller details** · The three sliders send `/cgv/light` with three OSC floats (`,fff`, root, stem, leaf, 0–1). Auto sends `/cgv/auto` with integer `1`. The controller sends at about 20 Hz to `127.0.0.1:9013` over UDP. In TouchDesigner, `/project1/osc_light` receives the messages and `/project1/sensor_latest` shows the resulting values on a 0–100 scale.

<details>
<summary>If the sliders seem unresponsive</summary>

Check that the timeline is playing and the OSC project is open. In `/project1/sensor_status`, **READY** means no packet has arrived yet, **OSC** indicates recent input and **HOLD** means the stream stopped. The controller's “Sending” label only confirms local transmission. Close any duplicate instance using UDP 9013. If Python or Tkinter is unavailable, close the controller and turn off **Play Auto Demo** on `/project1/r2_visual_control`. Use its three **Simulate** controls directly.

</details>

## Connect the installation

Use an Arduino Uno R3, a USB data cable, three HW-072 light sensor modules with digital outputs and a light source. The [wiring diagram](Arduino/Hardware/Green_Vein_Circuit_Connection.svg) is also available as an [editable Fritzing file](Arduino/Hardware/Green_Vein_Circuit_Connection.fzz).

| Zone | Module DO → Uno | Visual response | Live mapping |
| --- | --- | --- | --- |
| Root / trunk | D2 | Root pulse and trunk | Track 3 · bass volume |
| Stem | D3 | Branching ribbons | Track 2 · chord volume and track 3 Echo feedback |
| Leaf | D4 | Folded leaves and canopy | Track 4 · pad volume and Echo feedback |

1. With the Uno disconnected, wire the three DO pins as shown above. Connect each module's VCC to 5V and GND to the common ground. Use **DO**, leaving AO unused.
2. Connect the board over USB. Open [tree_aduino.ino](Arduino/tree_aduino/tree_aduino.ino) in Arduino IDE, select **Arduino Uno** and the board's port, then upload. Close Serial Monitor and Serial Plotter so TouchDesigner can use the port.
3. Open **[Green Vein - Sensors.toe](TouchDesigner/Green%20Vein%20-%20Sensors.toe)**. Select `/project1/serial1`, press **P** if needed, choose the board's actual port, set **9600 baud, 8N1** and switch **Active** on. The saved port is a placeholder. The serial connection starts off.
4. In `/project1/r2_visual_control`, keep **Input Source → Live Arduino** and **Live Sensor Type → Digital DO**. Illuminate one sensor at a time. Adjust each module's potentiometer until the LED switches between ambient light and the flashlight. The matching column of `sensor_latest` should rise toward 100 and fall toward zero when covered.
5. Check `sensor_status` for **LIVE**. **WAITING** means no valid sample yet. **STALE** means more than one second without a valid sample. Check the port, close other serial apps and confirm the sketch is sending three comma-separated numbers per line. Stop Live playback before disconnecting the board.

The sketch sends `Light1,Light2,Light3` once and then approximately 20 rows per second. Intermediate values come from smoothing digital transitions. The visual threshold is 50. If a channel behaves backwards, use the matching **Invert Live** toggle for the visuals. To reverse both sound and image for modules with opposite polarity, adjust `mapLight()` in the sketch and upload it again.

## Add Ableton Live

Both editions work with **Live 12 Suite 12.4.16**, Max for Live and TDAbleton 2.5.2. The software and Max devices are installed separately. **Connect** is off by default so you can preview the visuals independently.

1. Follow the [TDAbleton setup guide](Ableton/README.md#english). Open **[Green Vein Original.als](Ableton/Green%20Vein%20Original.als)** to hear the installation’s original chords, bass and pad. Keep all three included WAV files in [Ableton/Samples/Imported](Ableton/Samples/Imported).
2. **Lower the monitor volume and set Echo feedback on tracks 3 and 4 to 35% before playback.** Enable **Connect** at `/project1/tdAbletonPackage/tdAbleton`. In Arrangement View, select **1.1.1** and press **Space**. Expand the first group and watch the three track faders as you change the light. Track 3's Echo starts bypassed.
3. If the faders stay still, check the **TouchDesigner** control surface in Live. If a component reports a missing target, reselect tracks 3, 2 and 4 on `abletonTrack`, `abletonTrack2` and `abletonTrack3`, respectively. For `abletonParameter` and `abletonParameter2`, choose **Echo → Feedback** on tracks 3 and 4.

[Green Vein Demo.als](Ableton/Green%20Vein%20Demo.als) offers the same controls with three alternative synthesized loops. Both TouchDesigner projects limit the Echo feedback they send to 75%. See the [sample list and saved feedback levels](Ableton/README.md#english). The [Python callbacks](TouchDesigner/Source) are embedded in both projects and included here for reading.

*Built from the R13 portfolio project. The R13 setup was tested with the OSC controls and both Live Sets. The sensor check used serial data from an emulated Uno running the compiled sketch. Physical sensors were not connected.*
