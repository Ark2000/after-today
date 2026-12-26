# 把 src 里的零件拼成一个可以双击打开的 index.html
import re,os,sys,json,base64,shutil
sys.stdout.reconfigure(encoding='utf-8')
D=os.path.dirname(os.path.abspath(__file__));R=lambda f:open(D+'/'+f,encoding='utf-8').read()
M=D+'/../music/';MAN={k:v for k,v in json.load(open(M+'manifest.json',encoding='utf-8')).items() if not v.get('unused')}
t=R('base.html').replace('/*SKINS*/',R('skins.css')+R('stage.css')).replace('/*NEWS*/[]',R('news.json')).replace('/*NEWSDATE*/',json.load(open(D+'/news.date.json')))
art='const {apic,WHITE,man,DEF}=(()=>{'+R('art0.js')+'\n'+R('art.js')+'\nreturn{apic,WHITE,man,DEF}})();'
t=t.replace('/*ART*/',art).replace('/*SCENES*/',R('scenes.js')).replace('/*PLAY*/',R('play.js')).replace('/*MUSIC*/',R('music.js').replace('/*MANIFEST*/{}',json.dumps(MAN,separators=(',',':')))).replace('/*HOME*/',R('home.js')+'\n'+R('open3d.js')).replace('/*STAGE*/',R('stage.js')+'\n'+R('sets.js')+'\n'+R('pop.js')+'\n'+R('acts3d.js')).replace('/*HOME_CSS*/',R('home.css'))
au='\n'.join(f'<script type="text/plain" id="m_{k}">{base64.b64encode(open(M+v["file"],"rb").read()).decode()}</script>' for k,v in MAN.items())
assert '</script></body>' in t
full=t.replace('</script></body>','</script>\n'+au+'</body>');O=D+'/../'
W=lambda p,s:(os.makedirs(os.path.dirname(p),exist_ok=True),open(p,'w',encoding='utf-8',newline='\n').write(s))
W(O+'index.html',full);W(O+'site/index.html',t);W(O+'site/offline.html',full)  # index：双击就能玩；site：线上版，音乐按需下载
os.makedirs(O+'site/music',exist_ok=True)
for v in MAN.values():shutil.copy(M+v['file'],O+'site/music/')
if os.path.exists(O+'cover/cover.webp'):shutil.copy(O+'cover/cover.webp',O+'site/')
print(len(t),len(full))
