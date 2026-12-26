from pathlib import Path
import os,json,numpy as np,soundfile as sf,subprocess as sp,re,itertools
os.chdir(Path(__file__).parent)
ff='C:/Program Files/Virtual Desktop Streamer/ffmpeg.exe'
M=json.loads(Path('../manifest.json').read_text())
rows={};total=0;R=44100
def db(v):return 20*np.log10(max(1e-10,float(v)))
def rms(x):return np.sqrt(np.mean(x*x))
def spec(x):
 f=np.fft.rfftfreq(2048,1/R)
 p=(abs(np.fft.rfft(x[:len(x)//2048*2048].reshape(-1,2048)*np.hanning(2048)))**2).sum(0)
 return (p*f).sum()/p.sum(),100*p[f>5000].sum()/p.sum(),p/p.sum()
for n,m in M.items():
 file='../'+m['file'];total+=os.stat(file).st_size
 x,s=sf.read(file,dtype='float32',always_2d=True)
 assert s==R and x.shape[1]==(1 if n.startswith('sfx') else 2) and np.isfinite(x).all() and abs(x).max()<1 and abs(len(x)/s-m['dur'])<.0001
 fx='apad=whole_dur=0.41,' if len(x)<R*.4 else ''
 st=sp.run([ff,'-hide_banner','-nostats','-i',file,'-af',fx+'ebur128=peak=true','-f','null','-'],capture_output=True).stderr.decode(errors='ignore').split('Summary:')[-1]
 lu,pk=[float(re.search(k+r':\s+([-\d.]+)',st)[1]) for k in ['I','Peak']]
 a=x.mean(1);cent,hi,_=spec(a)
 meta=json.loads(Path(n+'.json').read_text());events=meta.pop('events')
 above=sum(k>76 and p!=128 for t,p,k in events)
 I=round(m['loop']*R);body=a[:I] if I else a
 gap=max([len(list(g)) if z else 0 for z,g in itertools.groupby(np.mean(body[:len(body)//441*441].reshape(-1,441)**2,1)<1e-6)])*.01
 result=dict(**meta,duration=len(a)/R,lufs=lu,dBTP=pk,centroidHz=round(cent,1),over5kPercent=round(hi,6),gapSec=round(gap,3),highOnsetsPerSec=above*R/len(body),peakSample=float(abs(x).max()),nonfinite=0,clipped=0)
 if I:
  tail=x[I:];mix=tail+x[:len(tail)];w=4410
  jump=db(rms(mix[:w]))-db(rms(x[I-w:I]))
  step=db(abs(mix[0]-x[I-1]).max())
  result.update(seam100msDB=round(jump,2),boundaryStepDBFS=round(step,2),extraStepDBFS=db(abs(x[0]).max()),overlapPeak=db(abs(mix).max()))
 if n=='flight':
  cuts=[]
  for t in range(0,24,2):
   j=t*R;c,h,p=spec(a[j:j+2*R])
   cuts.append(dict(second=t,centroid=round(c,1),rmsDB=round(db(rms(a[j:j+2*R])),2),spectralDistance=round(float(abs(p-last).sum()/2),3) if t else None,impactDB=round(db(rms(a[j:j+4410])),1)))
   last=p
  Path('flight-cuts.json').write_text(json.dumps(cuts,indent=2))
 rows[n]=result
 print(n,lu,pk,round(cent),round(hi,4),round(gap,2),result.get('seam100msDB'),result.get('boundaryStepDBFS'),above,flush=True)
pairs=[]
for i,j in itertools.combinations([n for n in M if not n.startswith('sfx')],2):
 pairs.append([i,j,[k for k in ['bpm','key','ensemble','beats'] if rows[i][k]==rows[j][k]]])
Path('quality.json').write_text(json.dumps(dict(bytes=total,tracks=rows,pairwiseShared=pairs),indent=2,default=float))
print(total,[(i,j,p) for i,j,p in pairs if set(p)-{'beats'}])

