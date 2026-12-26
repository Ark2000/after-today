import os,sys,json,math,subprocess as sp,re,hashlib
from pathlib import Path
os.chdir(Path(__file__).parent)
sys.path.insert(0,'libs')
import tinysoundfont as ts,numpy as np,soundfile as sf
from scipy import signal as sig
from functools import lru_cache
ff='C:/Program Files/Virtual Desktop Streamer/ffmpeg.exe'
R=22050
S=ts.Synth(samplerate=R)
assert hashlib.sha256(Path('fluid.sf3').read_bytes()).hexdigest()=='2aacd036d7058d40a371846ef2f5dc5f130d648ab3837fe2626591ba49a71254'
sid=S.sfload('fluid.sf3')
def filt(x,f,kind='low',order=2):return sig.sosfilt(sig.butter(order,f,kind,fs=R,output='sos'),x,axis=0).astype('f')
def norm(x):
 a=np.pad(x,(0,(-len(x))%441)).reshape(-1,441)
 return x/max(.000001,np.sqrt((a*a).mean(1).max()))
@lru_cache(600)
def sample(p,k,v):
 S.sounds_off();S.generate_simple(1024)
 S.program_select(0,sid,128 if p==128 else 0,p%128)
 S.noteon(0,k,v)
 x=np.frombuffer(S.generate_simple(R*(2 if p==128 else 9)),'f').reshape(-1,2).mean(1)
 return norm(x)
def init(n,bpm,beats,bars,key,band,tail=2.4):
 global name,B,M,L,D,y,r,events,meta
 name=n;B=60/bpm;M=beats;L=bars*M*B;D=L+tail
 y=np.zeros((round(D*R),2),'f');r=np.random.default_rng(sum(map(ord,n)));events=[]
 meta=dict(bpm=bpm,beats=M,bars=bars,key=key,ensemble=band)
def put(t,x,a,pan=0,att=.003,rel=.04):
 i=max(0,round(t*R));n=min(len(x),len(y)-i)
 if n<5:return
 z=x[:n].copy()*a
 for w,h in [(z,att),(z[::-1],rel)]:
  m=min(n,round(h*R));w[:m]*=np.sin(np.linspace(0,1.571,m))**2
 y[i:i+n,0]+=z*math.sqrt(1-pan);y[i:i+n,1]+=z*math.sqrt(1+pan)
def note(t,p,k,d,a=1,pan=0,att=None,rel=None):
 if not a:return
 t=max(0,t*B+r.normal(0,.006 if name=='flight' else .013))
 k=int(k);events.append((round(t,4),p,k))
 short=p in (0,4,24,26,32,45,128)
 h=d*B;release=rel if rel!=None else (.25 if short else .14)
 v=54 if p in (0,4,24) else 82 if name=='flight' else 70
 x=sample(p,k,v)[:round((h+release)*R)]
 put(t,x,a*r.uniform(.89,1.09),pan,att if att!=None else (.002 if short else min(.085,h*.28)),release)
def noise(t,h,f,a,pan=0,att=.003,hp=120):
 x=filt(filt(r.normal(size=round(h*R)),hp,'high'),f)
 put(t,norm(x),a,pan,att,h-att)
def pad(t,k,d,a,pan=0,cut=620,att=.32):
 u=np.arange(round((d*B+.36)*R))/R;f=440*2**((k-69)/12)
 x=sum(np.sin(6.283185*f*j*u+.19*j*np.sin(u*2.9)+u*j*w)/j**1.48 for j in range(1,8) for w in [-.88,.95])
 put(t*B,norm(filt(x,cut)),a,pan,att,.36)
 events.append((round(t*B,4),-1,int(k)))
def chord(t,p,ks,d,a,pan=0,roll=.01):
 for j,k in enumerate(ks):note(t+j*roll,p,k,d,a,pan+j*.09)
def drum(t,k,a):note(t,128,k,.28,a,-.08,.001,.22)
def room(a):
 for side in [-.8,.8]:noise(0,D,600,a,side,.48,58)
def meter(file):
 st=sp.run([ff,'-hide_banner','-nostats','-i',file,'-af','ebur128=peak=true','-f','null','-'],capture_output=True).stderr.decode(errors='ignore').split('Summary:')[-1]
 return [float(re.search(k+r':\s+([-\d.]+)',st)[1]) for k in ['I','Peak']]
def export(cut=3000,wet=.18,target=-20):
 sfx=name.startswith('sfx');file='../'+name+'.mp3'
 x=filt(filt(y,34,'high'),cut,'low',4)
 for c in range(2):
  u=np.arange(int(1.95*R))/R
  ir=filt(r.normal(size=len(u)),3200)*np.exp(-4.6*u);ir[:630]=0
  ir/=np.linalg.norm(ir)
  x[:,c]+=wet*sig.oaconvolve(x.mean(1),ir.astype('f'))[:len(x)]
 x/=x.std()+1e-8
 x=np.tanh(x/(5 if sfx else 3.4))
 if sfx:x=x.mean(1)
 n=int(R*min(D*.14,.48));x[-n:]*=np.linspace(1,0,n).reshape((-1,)+(1,)*(x.ndim-1))
 assert np.isfinite(x).all()
 wav=name+'.wav';sf.write(wav,x,R,subtype='FLOAT')
 lu,pk=meter(wav) if D>.4 else (-20,0)
 db=min(target-lu,-2.6-pk) if not sfx else min(-8-pk,target-lu) if D>.4 else -12
 for attempt in range(3):
  sp.run([ff,'-loglevel','error','-y','-i',wav,'-af',f'volume={db}dB','-ar','44100','-codec:a','libmp3lame','-joint_stereo','1','-b:a','64k' if sfx else '80k',file],check=True)
  if D<.4:break
  lu,pk=meter(file)
  if pk<-1.6 and (sfx or abs(lu-target)<.3):break
  db+=min(-2.1-pk,target-lu)
 path=Path('../manifest.json');m=json.loads(path.read_text()) if path.exists() else {}
 m[name]=dict(file=name+'.mp3',loop=0 if sfx or name=='flight' else round(L,9),dur=round(sf.info(file).duration,7),bpm=meta['bpm'] if not sfx else 0,gain=1.0)
 if 'flight' in m:m['flight']['unused']=True
 Path('next.json').write_text(json.dumps(m,indent=2));os.replace('next.json',path)
 Path(name+'.json').write_text(json.dumps(dict(**meta,events=events)))
 print(name,round(D,3),lu,pk,flush=True)
# Main cell D F E A G. The leap moves to the downbeat of the next phrase.
def flight():
 init('flight',120,4,12,'D minor → F','paper / strings / brass / reeds / organ / orchestra',1.65)
 lines=[[50,53,52,57,55],[50,53,52,57,55],[53,57,55,62,60],[55,58,57,64,62],[45,48,47,52,50],[57,60,58,65,64],[53,57,55,62,60],[50,53,52,57,55],[58,62,60,65,64],[62,65,64,69,67],[65,69,67,72,69]]
 for i,mel in enumerate(lines):
  t=i*4;b=[38,34,41,36,33,38,31,38,34,34,36][i]
  for j,(dt,h) in enumerate(zip([0,.75,1,2,3],[.62,.21,.85,.88,.76])):
   k=mel[j];a=[1,.67,.82,1.13,.8][j]
   if i in (3,4,7):
    pad(t+dt,k-12*(i==4),h*.62,a,.14,[1800,280,770][(3,4,7).index(i)],.014)
    if i==3:
     u=np.arange(int(h*B*.78*R))/R
     put((t+dt)*B,filt(np.sign(np.sin(2*np.pi*u*440*2**((k-69)/12))),1750),.48,-.27,.004,.044)
    if i==7:noise((t+dt)*B,.11,2700,.32,.4)
   else:
    p=[45,42,59,0,0,61,70,0,19,48,48][i]
    note(t+dt,p,k,h*(.41 if i in [2,5,6] else .94),a,-.18,.02,.085)
    if i>=9:note(t+dt,60,k-12,h*.89,a*.86,.28,.035,.11)
  if i==0:
   for z in [0,.5,1.75,2.5,3.5]:noise(z*B,.12,3600,.48,.25,.018,630)
  if i in (1,9,10):
   for z in [0,1.5,2,3.5]:drum(t+z,41,1.32);drum(t+z,36,.93)
   chord(t,48,[b+12,b+19,b+24],3.88,.55,-.44)
  if i==2:
   for z in range(8):noise(t*B+z*.25,.048,2400,.39,.44)
  if i in (4,7):
   for z in range(8):pad(t+z*.5,b,.15,.78,0,245,.007)
  elif i==8:
   chord(t,52,[53,57,62],3.8,.68,.21);note(t,19,b,3.8,.8)
  else:
   for z in [0,1.5,2.5,3]:note(t+z,[32,48,45,32,32,33,58,32,19,42,42][i],b+(7 if z==2.5 else 0),.44,.88)
  if i in (5,6):
   for z in [.75,2,3]:chord(t+z,56 if i==5 else 71,[53,57,62] if i==5 else [55,58],.23,.52,.2)
   if i==5:
    for z in [2.5,3,3.25,3.5,3.75]:drum(t+z,38,.83)
  if i==10:chord(t+2,49,[41,48,57,60],1.85,.78)
 for t in range(0,24,2):
  if t:noise(t-.205,.21,1700,.65,.3,.17)
  drum(t*2,36,.32 if t==22 else 1.44)
 y[round(21.965*R):round(22*R)]*=np.linspace(1,0,round(22*R)-round(21.965*R))[:,None]
 y[22*R:]=0
 noise(22,.14,420,.19);chord(44.1,4,[41,52,57,60,67],3.3,.23)
 export(4300,.135,-15)

# bpm, quarter notes per bar, tonal centre, scale, ensemble, bass degrees, lead, cutoff, room
scores={
'home':(60,4,50,'D minor','felt piano, cello, room','053413 053142 625340',42,2350,.23),
'zhao':(72,4,43,'G major','reed organ, section strings, frame drum','0034430 0531240 5236140',48,2820,.19),
'velan':(108,4,46,'Bb major','upright, jazz guitar, brushes, Rhodes','12501450 12505340 36412540 12501450',4,3550,.115),
'muzak':(96,4,53,'F major','nylon guitar, Rhodes, electric bass, rim','01405214 01405234 32561440 01405210',4,2850,.105),
'uneasy':(48,5,40,'E phrygian','low clarinet, bowed bass, air','0105 0103 6100',71,1710,.31),
'family':(84,3,48,'C major','nylon guitar, accordion, upright','04502314 04503140 53261430 04503140',21,3100,.16),
'office':(100,2.5,45,'A minor','pizzicato, clarinet, type bars','0432'+'1404 04321450 26534140 04321400 35120410 2410',71,3180,.085),
'machine':(92,3.5,42,'F# minor','filtered bass, detuned pads, low kit','05031240 05031243 52614340 05031240',-1,1870,.18),
'feed':(78,4,51,'Eb major','Rhodes, finger bass, dusty kit, guitar','25102514 25102510 53612540',26,2650,.14),
'night':(50,3,49,'Db major','muted trumpet, city air, soft pad','053124 053140 325140',59,1800,.38),
'sea':(54,4.5,41,'F minor','low strings, horn, hull','0560 0563 2154 6300',60,2280,.34),
'march':(86,2,46,'Bb minor','trombone, tuba, snare, footsteps','00356440 00354140 52631440 00356440 35144100 1400',57,3100,.21),
'alarm':(126,3.5,47,'B minor','cellos, viola, toms','00106540 00106543 32106540 55106540 32105400',41,2900,.135),
'meeting':(76,5,44,'Ab major','upright, bassoon, rim, electric piano','12450 12453 62540 12540',70,2550,.13),
'end_good':(68,4,52,'E major','felt piano, strings, acoustic guitar','0534 0531 2540 3140',24,2900,.255),
'end_bad':(58,3,48,'C minor','cello, reed organ, low piano','0654 0652 3154 3100',42,2150,.29),
'dead':(52,4,46,'Bb dorian','bowed strings, breath, felt piano','05 03 40',0,1550,.37)}
scores.update({
'machine2':(44,4,51,'Eb minor','organ, breath, bowed pad','0056 0035 2140',49,1320,.38),
'feed2':(112,4,40,'E dorian','syncopated electric bass, guitar, dry drums','03061450 03061240 52361440 03061400',26,3250,.097),
'family2':(64,4,53,'F lydian','felt piano, viola, nylon guitar','032450 032140 526140',41,2570,.215),
'office2':(90,3,47,'B phrygian','bassoon, dry piano, muted trombone','010521 010541 326540 010140 510140 1400',70,2270,.11),
'march2':(80,3,50,'D major','humming strings, choir, hand drum','00345140 00342540 52631040 00345140',48,2610,.225),
'night2':(46,4,42,'F# phrygian','bowed bass, rain, distant viola','01003 01005 21640',41,2380,.32),
'zhao2':(74,3,48,'C mixolydian','bassoon, warm horns, piano, low tom','034010 034012 532614 034010 431400',60,2640,.19),
'velan2':(116,3,43,'G dorian','accordion, acoustic bass, muted guitar, brush kit','02534014 02534013 53621040 02534014 35142140 1400',21,3200,.145)})
def score(n):
 bpm,m,root,key,band,chart,lead,lp,wet=scores[n]
 seq=chart.replace(' ','');init(n,bpm,m,len(seq),key,band,2.1 if n=="dead" else 2.4)
 scale=[0,2,4,5,7,9,11] if 'major' in key else [0,1 if 'phrygian' in key else 2,3,5,7,8,10]
 if 'dorian' in key:scale=[0,2,3,5,7,9,10]
 if 'lydian' in key:scale=[0,2,4,6,7,9,11]
 if 'mixolydian' in key:scale=[0,2,4,5,7,9,10]
 def K(i):return root+12*(i//7)+scale[i%7]
 room(.085 if n in ('night','uneasy','dead','home') else .032)
 prev=[50,55,59]
 groups=chart.split();start=0
 for sec,g in enumerate(groups):
  for j,val in enumerate(g):
   i=start+j;t=i*m;q=int(val);b=K(q)
   while b>44:b-=12
   while b<31:b+=12
   c=[K(q+x) for x in (2,4,6 if n in ('velan','muzak','feed','meeting','night') or i%4==1 else 7)]
   opts=[sorted([v+12*((z-v+6)//12) for v in c]) for z in range(51,60)]
   c=min(opts,key=lambda v:sum(abs(a-h) for a,h in zip(v,prev))+.44*abs(v[1]-55));prev=c
   def N(z,p,k,h,a,pan=0,**kw):note(t+z,p,k,h,a,pan,**kw)
   def C(z,p,h,a,roll=.018):chord(t+z,p,c,h,a,-.36,roll)
   def F(z,h,f,a,pan=.25,att=.004):noise((t+z)*B,h,f,a,pan,att)
   def Dm(z,k,a):drum(t+z,k,a)
   def P(h,a):
    for ix,k in enumerate(c):pad(t,k,h,a,-.4+ix*.37)
   alt=sec%2;bridge=sec==2;last=i==len(seq)-1
   if n=='machine2':
    N(0,19,b,4.04,.48,att=.76,rel=.61)
    for ix,k in enumerate(c):pad(t,k,4.14,.27,-.38+ix*.35,440,.92)
    F(.25,4.78,820,.23,.41 if j%2 else -.41,2.13)
    if sec:N(.56,20,c[0]-12,3.54,.27,-.2,att=.77,rel=.63)
   elif n=='feed2':
    line=[(0,0),(.73,12),(1.5,7),(2.25,10),(2.75,12),(3.5,7)] if i%2 else [(0,0),(1,7),(1.74,10),(2,12),(3.24,3)]
    for z,k in line:N(z,33,b+k,.31 if z else .64,1 if not z else .75)
    for z in [0,1.75,2.51] if not bridge else [0,1.5,3.5]:Dm(z,36,.83)
    for z in [1,3]:Dm(z,38,.52);F(z+.025,.13,3450,.28)
    for z in [.5,1.25,2.5,3.75] if alt else [.5,1.5,2.75]:C(z,28,.114,.32,.008)
    if sec and i%2:C(.11,4,1.05,.23)
   elif n=='family2':
    N(0,0,b,3.91,.8);C(.36,0,3.54,.37,.071)
    N(1.49,24,c[0],1.47,.57,-.35);N(2.52,24,c[2],1.28,.45,-.22)
    if sec:N(0,42,b+12,3.99,.48,.34,att=.36,rel=.42)
    if bridge:N(3,0,c[1]+12,.86,.3)
   elif n=='office2':
    N(0,0,b,1.32,.94)
    for z in ([1,2.5] if i%3==2 else [1,2]):C(z,0,.26,.44,.008)
    if sec:N(.56,57,b+12,2.33,.37,-.31)
    if i%2:F(2.72,.093,1260,.17)
   elif n=='march2':
    N(0,42,b,2.95,.61,att=.22);C(.05,52,2.96,.25)
    for z in [0,2,2.5] if i%2 else [0,1.5]:Dm(z,64 if z else 41,.44 if z else .75)
    if sec:N(.05,49,c[1],2.96,.42,-.37,att=.34)
    if bridge:F(1.5,.3,1490,.27)
   elif n=='night2':
    N(0,43,b,4.12,.76,-.08,att=.55,rel=.78)
    for side in [-.6,.6]:
     F(0,B*4+.58,3150,.106,side,.18)
     for z in r.uniform(0,4,21):F(z,.064,2200,.066,side,.007)
    if sec:pad(t,b+13 if j==2 else b+7,3.63,.27,.24,275,.9)
   elif n=='zhao2':
    N(0,70,b+12,2.75,.62,-.22);N(0,0,b,2.62,.78)
    C(1.52 if j%2 else .75,0,1.29,.38,.032)
    if i%2==0:Dm(0,41,.62)
    if sec:N(.74,48,c[0],2.18,.37,.31)
    if bridge:Dm(2,45,.36)
   elif n=='velan2':
    N(0,32,b,.79,.95);N(1.67 if j%2 else 2,32,b+7,.66,.57)
    for z in ([.67,1.67,2.65] if alt else [1,2]):C(z,28,.22,.36,.017)
    F(0,.43,2850,.24,-.33,.18);F(2,.25,3020,.16,.24,.064)
    if sec:Dm(1,37,.28)
    if bridge:N(2.5,32,b+10,.4,.49)
   elif n=='home':
    N(0,0,b,3.55,.95,-.12,att=.018);C(.12 if j%2==0 else .8,0,2.68,.56,.058)
    if alt or bridge:N(2.55 if j%2 else 3,0,c[1]+(12 if bridge else 0),.94,.47,.15)
   elif n=='zhao':
    N(0,48,b,3.91,.76);C(0,20,3.76,.43)
    for z in [0,2]:Dm(z,41,.62 if z==0 else .39)
    if sec:N(2,42,b+7,1.86,.49,.33)
   elif n=='velan':
    nxt=K(int(seq[(i+1)%len(seq)]))
    while nxt>44:nxt-=12
    for z,k in enumerate([b,b+(7 if j%2 else 12),b+(3 if K(q+2)-K(q)==3 else 4),nxt+(1 if i%2 else -1)]):
     N(z,32,k,.74,.93 if z%2==0 else .71)
     F(z+.05,.335,3650,.22 if z%2 else .13,-.27,.13)
    for z in ([.66,2,3.66] if j%2 else [0,1.66,3]):C(z,26,.31,.37)
    if sec:
     for z in [1,3]:Dm(z,37,.31)
   elif n=='muzak':
    for z,k in [(0,b),(1.52,b+7),(2,b+7),(3.5,b)]:N(z,33,k,.44,.69)
    for z in ([.5,1.5,3] if i%2 else [0,1,2.5]):C(z,24,.54,.4,.024)
    for z in [1,2.5]:Dm(z,37,.23);F(z,.178,3400,.11)
    if sec:P(3.8,.12)
   elif n=='uneasy':
    if j!=2:
     N(0,43,b,3.2 if j else 4.84,.76,att=.58,rel=.54)
     if sec:pad(t,b+12,3,.26,.3)
    if j==2:F(1,2.25,300,.21,-.35,.92)
   elif n=='family':
    N(0,24,b+12,2.55,.84)
    for z in [1,2]:C(z,24,.73,.43 if z==1 else .31,.046)
    if sec:N(0,32,b,1.52,.59)
    if bridge:N(2.5,24,c[-1],.41,.35,.32)
   elif n=='office':
    for z in [0,1.5]:N(z,45,b+(7 if z else 0),.34,.82)
    if j%3:C(.5,45,.21,.31)
    for z in ([1,1.22,2] if alt else [.5,2]):F(z,.053,2250,.21);F(z+.047,.032,930,.11,-.24)
   elif n=='machine':
    for l,z in enumerate([0,.75,1.5,2,2.75] if not bridge else [0,1,1.75,2.5]):
     pad(t+z,b+[0,0,7,12,7][l],.16,.8 if l==0 else .46,0,225+165*(1+math.sin(i*.38+l*.26)),.035)
    P(3.13,.19)
    if sec:Dm(0,36,.59);F(2,.23,920,.2)
   elif n=='feed':
    for z in ([0,1.8,2.56] if i%2 else [0,.79,2.4,3.78]):Dm(z,36,1)
    for z in [1.08,3.06]:Dm(z,38,.57);F(z,.21,2800,.27)
    for z in np.arange(0,4,.5):F(z+r.uniform(.01,.09),.095,4150,.16,-.34)
    N(.06,33,b,1.52,.87);N(2.55,33,b+7,1.14,.59)
    C(.085,4,1.96,.48,.043);C(2.82 if alt else 3.12,4,.55,.34)
   elif n=='night':
    pad(t,b,2.97,.42);P(2.67,.16)
    if j%3==1:F(0,3.3,460,.17,-.44,1.57)
   elif n=='sea':
    N(0,48,b,4.41,.79,att=.9,rel=.52);N(.3,42,b+7,3.9,.42,.3,att=.78)
    Dm(0,41,.92);F(0,.92,205,.44)
    if sec:C(.55,49,3.91,.28)
    if bridge or alt:Dm(3,43,.59)
   elif n=='march':
    N(0,58,b,1.38,.85);N(1,57,c[0],.61,.38,-.34)
    for z in [0,1]:F(z,.275,440,.38,-.2);F(z+.075,.21,730,.26)
    Dm(1,38,.48)
    if sec and i%2:Dm(1.68,38,.24);Dm(1.83,38,.19)
    if bridge:C(0,60,1.76,.25)
   elif n=='alarm':
    for z,k in enumerate([b,b+7,b,b+12,b+7,b,b+7] if not bridge else [b,b,b+12,b+7,b,b+7,b+12]):
     N(z/2,42,k,.33,.86 if z in (0,3,5) else .49,-.21,att=.016,rel=.066)
    for z in [0,1.5,2.5]:Dm(z,41 if z==0 else 45,.74 if z==0 else .45)
    if sec:C(.03,48,3.28,.29)
   elif n=='meeting':
    for z,k in [(0,b),(1.5,b+7),(3,b+12),(4.5,b-1)]:N(z,32,k,.66,.84)
    C(2 if alt else .5,4,1.27,.33);Dm(3,37,.32)
    if bridge:F(1,.44,2100,.19)
   elif n=='end_good':
    N(0,0,b,3.75,.88);C(.32,0,2.95,.51,.063)
    if sec:C(0,48,3.91,.37)
    if bridge:N(2,42,b+12,1.93,.61)
   elif n=='end_bad':
    N(0,0,b,2.67,.82);C(.12,20,2.65,.31,.04)
    if sec:N(1.5,0,c[1],1.33,.48,-.3)
   else:
    N(0,49,b,3.77,.61,att=.89);P(3.78,.19)
   # Lead phrases span two bars. Expansion, displacement, inversion and cadence.
   if j%2:continue
   lengths=min(2,len(g)-j)*m
   theme=[0,2,1,4,3]
   variants=[theme,[4,5,4,2,1,0],[2,1,-1,0],[3,2,0,1,-1]]
   melody=variants[(j//2)%4].copy()
   if alt:melody=[x+2 for x in melody[::-1]] if j else [0,2,1,4,5,3]
   if bridge:melody=[4-x for x in melody]
   if j+2>=len(g):melody=[2,4,1,0] if sec==len(groups)-1 else [3,1,2]
   shift=7 if root<49 else 0
   if n in ['uneasy','sea','end_bad','home','meeting']:shift=0
   if n=='uneasy':melody=([4,3] if not sec else melody[:2]) if j else melody[:3]
   if n=='night' and j==2:continue
   if n=='night2' and j>0:continue
   if n=='machine2' and not j:melody=[0,2,1] if not sec else [2,1,0]
   if n=='machine2' and j:melody=[4,3]
   if n=='velan2' and j==4:continue
   if n=='dead':melody=[0,2] if not sec else [1,4] if alt else [3]
   if n=='home' and j==0 and not sec:shift=0
   if n in ['office','march','alarm'] and j==4:continue
   rhythm={'velan2':[0,.11,.33,.44,.67,.83],'feed2':[.0625,.215,.31,.53,.68,.81],'zhao2':[0,.33,.41,.5,.73,.84],'march2':[0,.25,.33,.5,.68,.83],'office2':[.16,.32,.49,.59,.83,.91],'velan':[.083,.25,.335,.58,.75,.83],'muzak':[.0625,.25,.4375,.5,.69,.875],'feed':[.09,.22,.39,.57,.72,.84],'family':[0,1/6,.32,.5,.83,.91],'march':[0,.25,.375,.5,.75,.875],'office':[0,.2,.3,.6,.8,.9],'alarm':[0,2/7,3/7,4/7,5/7,6/7],'meeting':[.1,.25,.45,.6,.8,.9]}.get(n,[.035,.26,.385,.52,.73,.89])
   if len(melody)<=4:rhythm=[.09,.34,.58,.78]
   for h,x in enumerate(melody):
    z=lengths*rhythm[h];dur=lengths*((rhythm[h+1] if h+1<len(melody) else .963)-rhythm[h])
    k=K(x+shift+(q if j and q<=3 else 0))
    if n=="uneasy" and k<40:k+=12
    if n=='home' and sec==0 and j==0:z+=.24
    if lead==-1:pad(t+z,k,dur*.62,.34,.28,710,.14)
    else:
     ratio=.58 if n in ('office','velan','meeting') else .48 if n in ('night','uneasy','dead') else .9
     N(z,lead,k,dur*ratio,.68 if n in ('night','uneasy','muzak','feed','dead') else .91,.23)
  start+=len(g)
 # Anticipate the returning tonic across the join, preserving each groove.
 if n in ('home','family','office','machine','feed','meeting','alarm','uneasy'):
  instrument,level={'home':(42,.77),'family':(21,.76),'office':(71,.69),'machine':(-1,.78),'feed':(4,.9),'meeting':(70,.63),'alarm':(48,.86),'uneasy':(43,.4)}[n]
  k=root-12 if n in ('machine','feed','alarm') else root
  if instrument<0:pad(L/B-.6,k,.89,level,.15,325,.16)
  else:note(L/B-.45,instrument,k,.67,level,.16,.085,.22)
 # Ease the opening pickup against the previous release.
 if n in ('alarm','velan2','zhao2'):
  a={'alarm':.43,'velan2':.45,'zhao2':.64}[n]
  u=np.linspace(0,np.pi/2,round(.245*R))
  y[:len(u)]*=(a+(1-a)*np.sin(u)**2)[:,None]
 export(lp,wet,-22.5 if n in ('night','uneasy','night2') else -20)

def effects():
 for n,h in zip('tick swipe flip thud rip scratch up down friend end'.split(),[.105,.32,.37,.29,.455,.07,.66,.61,1.22,2.51]):
  init('sfx_'+n,60,1,0,'—','foley',h)
  if n=='tick':noise(0,.064,1240,1);noise(.023,.062,670,.33)
  elif n=='swipe':noise(0,h,1540,.9,0,.108,345)
  elif n=='flip':
   for t in [0,.053,.18]:noise(t,.16,2860,.86,0,.041,820)
   noise(.21,.122,640,.7)
  elif n=='thud':
   noise(0,.24,195,1,0,.005,52);noise(.011,.077,1270,.7);noise(.069,.144,310,.43)
  elif n=='rip':
   noise(0,.43,2900,.57,0,.13,620)
   for t in np.sort(r.uniform(.014,.411,39)):noise(t,r.uniform(.018,.055),r.uniform(1500,4130),r.uniform(.45,1.35),0,.002,680)
  elif n=='scratch':noise(0,h,3200,.9,0,.012,950)
  else:
   ks={'up':[48,53],'down':[48,43],'friend':[50,53,57],'end':[38,50,53,52,45]}[n]
   for j,k in enumerate(ks):
    t=j*h*.53/len(ks);note(t,0,k,h*.63-t,.83,0,.009,h*.34)
   noise(0,h*.9,865,.13,0,h*.22)
  export(3450 if n in ('scratch','rip','flip') else 2250,.022,-23)
if __name__=='__main__':
 for n in sys.argv[1:] or ['flight',*list(scores)[:4],'sfx',*list(scores)[4:]]:
  if n=='flight':flight()
  elif n=='sfx':effects()
  else:score(n)

