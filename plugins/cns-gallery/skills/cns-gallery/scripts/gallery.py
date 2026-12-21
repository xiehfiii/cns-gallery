"""Search the gallery's public API locally. No manuscript, query or data upload."""
import argparse,sys,json,re,hashlib,shutil,subprocess,concurrent.futures as cf
from urllib.parse import urlsplit
from pathlib import Path
from collections import Counter
from io import BytesIO
from datetime import datetime,timezone
ROOT='https://daydayup-xq.github.io/cns-paper-figure-gallery/api/v1/'
HOSTS={'daydayup-xq.github.io','media.springernature.com','ars.els-cdn.com','www.science.org','cdn.ncbi.nlm.nih.gov','pmc.ncbi.nlm.nih.gov'}
def fetch(url):
 u=urlsplit(url)
 if u.scheme!='https' or u.hostname not in HOSTS or u.username or u.password or u.port not in [None,443]:raise ValueError('Source needs manual review')
 if shutil.which('curl'):
  return subprocess.run(['curl','-q','--proto','=https','--max-time','20','--max-filesize','14000000','-fsS',url],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
 import urllib.request
 class Direct(urllib.request.HTTPRedirectHandler):
  def redirect_request(self,*a):return None
 with urllib.request.build_opener(Direct()).open(url,timeout=20) as f:
  data=f.read(14000001)
  if len(data)>14000000:raise ValueError('Image too large')
  return data
def catalog(args):
 cache=args.out/'cache';cache.mkdir(exist_ok=True)
 f=cache/'manifest.json'
 try:
  raw=fetch(ROOT+'manifest.json');m=json.loads(raw);assert 0<int(m['endpoints']['docs_chunk_count'])<=400;f.write_bytes(raw)
 except Exception:
  if not f.exists():raise RuntimeError('Gallery unavailable and no local manifest')
  print('Offline manifest',file=sys.stderr);m=json.loads(f.read_bytes())
 ver=hashlib.sha256(f.read_bytes()).hexdigest()[:12]
 def shard(i):
  target=cache/f'{ver}_{i:02}.json'
  try:
   if target.exists() and not args.refresh:return json.loads(target.read_bytes())['items']
   raw=fetch(ROOT+f'search/docs/{i:02}.json');j=json.loads(raw);assert j['chunk']==i and isinstance(j['items'],list)
   target.write_bytes(raw);return j['items']
  except Exception as e:
   print(f'Unavailable shard {i}: {type(e).__name__}',file=sys.stderr)
   return json.loads(target.read_bytes())['items'] if target.exists() else []
 with cf.ThreadPoolExecutor(5) as pool:items=[a for v in pool.map(shard,range(int(m['endpoints']['docs_chunk_count']))) for a in v]
 print('Indexed',len(items),'of',m['counts']['total'],'as of',m['updated_at'])
 if not items:raise RuntimeError('Gallery index unavailable')
 return items,m
def preview(a,out,hd):
 from PIL import Image
 path=out/('ref_'+str(int(a['doc']))+'.png')
 for field in (['hd','img'] if hd else ['img','hd']):
  try:
   data=fetch(a[field]);im=Image.open(BytesIO(data))
   if im.width*im.height>42000000:continue
   im=im.convert('RGBA');bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);im=bg.convert('RGB')
   im.thumbnail((1450,1450));im.save(path)
   z=im.copy();z.thumbnail((850,850))
   c=Counter(v for v in (z.get_flattened_data() if hasattr(z,"get_flattened_data") else z.getdata()) if max(v)-min(v)>43 and min(v)<200 and max(v)>65)
   picked=[]
   for rgb,_ in c.most_common(1000):
    if all(sum((k-l)**2 for k,l in zip(rgb,prev))>42**2 for prev in picked):picked.append(rgb)
    if len(picked)>=8:break
   return {'preview':path.name,'accessed':a[field],'sampled':['#%02X%02X%02X'%v for v in picked]}
  except Exception as e:err=type(e).__name__
 return {'preview':None,'failure':err}
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('query',nargs='*');p.add_argument('--out',required=True,type=Path);p.add_argument('--journal',default='')
 p.add_argument('--section',choices=['hero','results']);p.add_argument('--flagship',action='store_true');p.add_argument('--limit',type=int,default=12)
 p.add_argument('--preview',type=int,default=0);p.add_argument('--hd',action='store_true');p.add_argument('--refresh',action='store_true')
 p.add_argument('--ids',nargs='+',type=int);p.add_argument('--year',type=int)
 args=p.parse_args()
 if not args.ids and not args.query:p.error('Provide English topic words or --ids')
 args.out.mkdir(parents=True,exist_ok=True)
 items,m=catalog(args);found=[]
 for a in items:
  if args.ids:
   if a['doc'] in args.ids:found.append((len(args.ids)-args.ids.index(a['doc']),a))
   continue
  if args.journal and args.journal.lower()!=a['j'].lower():continue
  if args.year and args.year!=a['y']:continue
  if args.section and args.section!=a['sec']:continue
  if args.flagship and a['tier']!='flagship':continue
  title=a['title'].lower();rest=json.dumps([a.get(k) for k in ['tags','pat','cap','j','doi']]).lower()
  scores=[(6 if term.lower() in title else 0)+(3 if term.lower() in rest else 0) for term in args.query]
  if not scores or not scores[0]:continue
  found.append((sum(scores)+sum(bool(v) for v in scores)*5,a))
 found.sort(key=lambda z:-z[0]);sel=[a for _,a in found[:max(1,min(100,args.limit))]]
 if args.preview:
  with cf.ThreadPoolExecutor(3) as pool:
   for a,v in zip(sel,pool.map(lambda x:preview(x,args.out,args.hd),sel[:max(0,min(20,args.preview))])):a.update(v)
 report=dict(queried_utc=datetime.now(timezone.utc).isoformat(),query=args.query,ids=args.ids,manifest=m['updated_at'],indexed=len(items),total=m['counts']['total'],matches=len(found),items=sel)
 file=args.out/('search_'+hashlib.sha256(str(sys.argv[1:]).encode()).hexdigest()[:10]+'.json')
 file.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(file)
 for a in sel:print(a['doc'],a['j'],a['y'],a['fig'],a['title'][:85],a.get('preview',''),a.get('failure',''))
if __name__=='__main__':main()
