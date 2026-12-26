import json,os
from pathlib import Path
os.chdir(Path(__file__).parent)
M=json.loads(Path('../manifest.json').read_text())
Q=json.loads(Path('quality.json').read_text())
rows=Q['tracks']
loop=[n for n in M if M[n]['loop']]
assert len(M)==36 and len(loop)==25 and M['flight']['unused']
assert Q['bytes']<20000000
s="""# 今天之后 · 音乐清单

最初的五音动机为 D–F–E–A–G。各场景会移调、倒影、分句或改变节奏。播放器应按 loop 秒启动下一份，上一份自然放完。dur 包含尾音。flight 已停用。音效为单声道 64 kbps，配乐为双声道 80 kbps，交付采样率均为 44.1 kHz。

| 曲名 | 全长 / 秒 | 循环 / 秒 | BPM | 拍号 | 调式 | 配器 | LUFS | dBTP |
|---|---:|---:|---:|---|---|---|---:|---:|
"""
for n in sorted(M):
 t=rows[n];m=M[n];b=t['beats']
 meter=f'{int(b)}/4' if b==int(b) else f'{int(2*b)}/8'
 if n.startswith('sfx'):meter='—'
 if n in loop:
  assert abs(t['bars']*b*60/t['bpm']-m['loop'])<.0001
  lo,hi=(20,30) if n=='dead' else (40,60) if n.startswith('end_') else (60,90)
  assert lo<=m['loop']<t['duration']<=hi
  assert abs(t['lufs']-(-22.5 if n in ('night','night2','uneasy') else -20))<1.5
  assert t['highOnsetsPerSec']==0
 assert t['dBTP']<-1.5
 s+=f"| {n} | {t['duration']:.3f} | {m['loop']:.3f} | {m['bpm'] or '—'} | {meter} | {t['key']} | {t['ensemble']} | {t['lufs']} | {t['dBTP']} |\n"
s+="""
## 复现与检查

在 work 下用 Windows x64 Python 3.12 运行以下命令。所用版本为 numpy 2.5.1、scipy 1.18.1、soundfile 0.14.0。tinysoundfont 0.3.7 已置于 libs，音源为 fluid.sf3。换机器时按需修改 render.py 和 check.py 内的 FFmpeg 路径。

```bash
python render.py
python check.py
python report.py
```

也可以将曲名作为 render.py 参数单独渲染，sfx 会重做整组音效。内部混音采样率为 22.05 kHz。钢琴采用低力度采样和柔化处理，刷奏、纸张、脚步、雨声等用滤波噪声及鼓组模拟。低音单簧管角色使用低音区单簧管音色。

quality.json 保存逐曲结果和两两比较。频谱重心按功率加权。静音按连续 10 毫秒块低于 −60 dBFS 计算，循环曲排除尾音。高音起音按乐谱中超过 MIDI 76 的非鼓音符计算。接缝在解码后叠加尾音，记录前后 100 毫秒 RMS 差、边界采样变化和叠加峰值。短于 400 毫秒的音效测量 LUFS 时补静音至 410 毫秒，数值仅供参考。未做人工试听或浏览器内联调。
"""
Path('../TRACKS.md').write_text(s,encoding='utf8')
for k in ['seam100msDB','extraStepDBFS','overlapPeak','over5kPercent','gapSec','dBTP']:
 print(k,max((abs(rows[n][k]) if k=='seam100msDB' else rows[n][k],n) for n in loop))
print(Q['bytes'],sum(M[n]['loop'] for n in loop))

