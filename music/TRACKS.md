# 今天之后 · 音乐清单

最初的五音动机为 D–F–E–A–G。各场景会移调、倒影、分句或改变节奏。播放器应按 loop 秒启动下一份，上一份自然放完。dur 包含尾音。flight 已停用。音效为单声道 64 kbps，配乐为双声道 80 kbps，交付采样率均为 44.1 kHz。

| 曲名 | 全长 / 秒 | 循环 / 秒 | BPM | 拍号 | 调式 | 配器 | LUFS | dBTP |
|---|---:|---:|---:|---|---|---|---:|---:|
| alarm | 69.067 | 66.667 | 126 | 7/8 | B minor | cellos, viola, toms | -20.0 | -11.7 |
| dead | 29.792 | 27.692 | 52 | 4/4 | Bb dorian | bowed strings, breath, felt piano | -20.0 | -11.1 |
| end_bad | 52.055 | 49.655 | 58 | 3/4 | C minor | cello, reed organ, low piano | -20.0 | -11.9 |
| end_good | 58.871 | 56.471 | 68 | 4/4 | E major | felt piano, strings, acoustic guitar | -20.0 | -11.3 |
| family | 70.971 | 68.571 | 84 | 3/4 | C major | nylon guitar, accordion, upright | -20.0 | -11.8 |
| family2 | 69.900 | 67.500 | 64 | 4/4 | F lydian | felt piano, viola, nylon guitar | -20.0 | -11.8 |
| feed | 76.246 | 73.846 | 78 | 4/4 | Eb major | Rhodes, finger bass, dusty kit, guitar | -20.0 | -11.1 |
| feed2 | 70.971 | 68.571 | 112 | 4/4 | E dorian | syncopated electric bass, guitar, dry drums | -20.0 | -11.3 |
| flight | 25.650 | 0.000 | 120 | 4/4 | D minor → F | paper / strings / brass / reeds / organ / orchestra | -15.0 | -5.8 |
| home | 74.400 | 72.000 | 60 | 4/4 | D minor | felt piano, cello, room | -20.0 | -11.7 |
| machine | 75.443 | 73.043 | 92 | 7/8 | F# minor | filtered bass, detuned pads, low kit | -20.0 | -11.0 |
| machine2 | 67.855 | 65.455 | 44 | 4/4 | Eb minor | organ, breath, bowed pad | -20.0 | -11.3 |
| march | 63.795 | 61.395 | 86 | 2/4 | Bb minor | trombone, tuba, snare, footsteps | -20.0 | -11.6 |
| march2 | 74.400 | 72.000 | 80 | 3/4 | D major | humming strings, choir, hand drum | -20.0 | -11.6 |
| meeting | 81.347 | 78.947 | 76 | 5/4 | Ab major | upright, bassoon, rim, electric piano | -20.0 | -11.4 |
| muzak | 82.400 | 80.000 | 96 | 4/4 | F major | nylon guitar, Rhodes, electric bass, rim | -20.0 | -11.8 |
| night | 67.200 | 64.800 | 50 | 3/4 | Db major | muted trumpet, city air, soft pad | -22.5 | -13.3 |
| night2 | 80.661 | 78.261 | 46 | 4/4 | F# phrygian | bowed bass, rain, distant viola | -22.5 | -13.6 |
| office | 68.400 | 66.000 | 100 | 5/8 | A minor | pizzicato, clarinet, type bars | -20.0 | -11.7 |
| office2 | 70.400 | 68.000 | 90 | 3/4 | B phrygian | bassoon, dry piano, muted trombone | -20.0 | -11.6 |
| sea | 82.400 | 80.000 | 54 | 9/8 | F minor | low strings, horn, hull | -20.0 | -11.2 |
| sfx_down | 0.610 | 0.000 | — | — | — | foley | -23.5 | -12.1 |
| sfx_end | 2.510 | 0.000 | — | — | — | foley | -23.5 | -11.8 |
| sfx_flip | 0.370 | 0.000 | — | — | — | foley | -25.7 | -13.8 |
| sfx_friend | 1.220 | 0.000 | — | — | — | foley | -23.5 | -12.7 |
| sfx_rip | 0.455 | 0.000 | — | — | — | foley | -23.5 | -12.7 |
| sfx_scratch | 0.070 | 0.000 | — | — | — | foley | -32.2 | -12.6 |
| sfx_swipe | 0.320 | 0.000 | — | — | — | foley | -27.5 | -14.9 |
| sfx_thud | 0.290 | 0.000 | — | — | — | foley | -29.6 | -14.3 |
| sfx_tick | 0.106 | 0.000 | — | — | — | foley | -32.9 | -14.4 |
| sfx_up | 0.660 | 0.000 | — | — | — | foley | -23.5 | -13.9 |
| uneasy | 77.400 | 75.000 | 48 | 5/4 | E phrygian | low clarinet, bowed bass, air | -22.5 | -14.3 |
| velan | 73.511 | 71.111 | 108 | 4/4 | Bb major | upright, jazz guitar, brushes, Rhodes | -20.0 | -11.6 |
| velan2 | 70.676 | 68.276 | 116 | 3/4 | G dorian | accordion, acoustic bass, muted guitar, brush kit | -20.0 | -10.6 |
| zhao | 72.400 | 70.000 | 72 | 4/4 | G major | reed organ, section strings, frame drum | -20.0 | -12.0 |
| zhao2 | 75.373 | 72.973 | 74 | 3/4 | C mixolydian | bassoon, warm horns, piano, low tom | -20.0 | -11.7 |

## 复现与检查

在 work 下用 Windows x64 Python 3.12 运行以下命令。所用版本为 numpy 2.5.1、scipy 1.18.1、soundfile 0.14.0。tinysoundfont 0.3.7 已置于 libs，音源为 fluid.sf3。换机器时按需修改 render.py 和 check.py 内的 FFmpeg 路径。

```bash
python render.py
python check.py
python report.py
```

也可以将曲名作为 render.py 参数单独渲染，sfx 会重做整组音效。内部混音采样率为 22.05 kHz。钢琴采用低力度采样和柔化处理，刷奏、纸张、脚步、雨声等用滤波噪声及鼓组模拟。低音单簧管角色使用低音区单簧管音色。

quality.json 保存逐曲结果和两两比较。频谱重心按功率加权。静音按连续 10 毫秒块低于 −60 dBFS 计算，循环曲排除尾音。高音起音按乐谱中超过 MIDI 76 的非鼓音符计算。接缝在解码后叠加尾音，记录前后 100 毫秒 RMS 差、边界采样变化和叠加峰值。短于 400 毫秒的音效测量 LUFS 时补静音至 410 毫秒，数值仅供参考。未做人工试听或浏览器内联调。
