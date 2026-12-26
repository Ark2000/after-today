# 每天发布前取一次头条。接口不允许网页跨域读取，所以在构建时写进 news.json；取不到就沿用旧的
import gzip,json,os,sys,time,urllib.request
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'news.json')
try:
    q=urllib.request.Request('https://aihot.news/api/v1/items',headers={'Accept-Encoding':'gzip','User-Agent':'Mozilla/5.0 (compatible; news-reader)'})
    with urllib.request.urlopen(q,timeout=30) as r:b=r.read();b=gzip.decompress(b) if r.headers.get('Content-Encoding')=='gzip' else b
    L=next(v for v in json.loads(b).values() if isinstance(v,list))
    N=[[x['title'],x['links']['aihot']] for x in L if str(x.get('links',{}).get('aihot','')).startswith('https:') and not x['title'].startswith('http')][:8]
    assert len(N)>3
    json.dump(N,open(F,'w',encoding='utf-8',newline='\n'),ensure_ascii=False);json.dump(time.strftime('%Y-%m-%d',time.gmtime(time.time()+28800)),open(F.replace('news.json','news.date.json'),'w'));print('头条',len(N),N[0][0])
except Exception as e:print('沿用旧头条：',repr(e),file=sys.stderr)
