from pathlib import Path
import json,re,csv,shutil
from datetime import datetime,timezone
from urllib.parse import urljoin,urlsplit
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
base=Path('work/seo-weekly-20261101/collect.py').read_text(encoding='utf8').split('R=Path(')[0]
exec(compile(base,'collector-parser','exec'))
R=Path(Path('work/seo-weekly-20261101/run.txt').read_text())
soft=json.loads((R/'evidencias/gsc-soft404.json').read_text(encoding='utf8'))
urls=re.findall(r'https://[^\s]+',soft['text'])
competitors=json.loads(Path('outputs/seo-total-quality/historico/2026-10-12_020305-inicial/concorrentes-cadastro-herdado.json').read_text(encoding='utf8'))
urls+=['https://totalquality.med.br/exames/mamografia','https://totalquality.med.br/blog/siglas-exames-laboratoriais']
urls += [c['dominio'] for c in competitors['empresas']]
urls=list(dict.fromkeys(urls))
def fetch(item):
 i,u=item;d={'url_solicitada':u,'consultado_em':datetime.now(timezone.utc).isoformat(),'metodo':'GET público; sem JavaScript'}
 try:
  try:r=urlopen(Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; SEO public audit)'}),timeout=16)
  except HTTPError as e:r=e
  with r:
   b=r.read(4000000);t=b.decode(r.headers.get_content_charset() or 'utf8',errors='replace');d.update(status_http=r.code,url_final=r.url,content_type=r.headers.get('Content-Type'))
  p=Page();p.feed(t);d.update(titulo=' '.join(p.title),h1=p.h1,canonical=p.canonicals,meta_robots=p.robots,links=p.links,texto='\n'.join(p.text),schema_types=p.schema_types)
  name=f'evidencias/seguimento-{i:02}.html';(R/name).write_text(t,encoding='utf8');d['evidencia_arquivo']=name
 except Exception as e:d['erro_coleta']=str(e)
 return d
with ThreadPoolExecutor(max_workers=4) as pool:data=list(pool.map(fetch,enumerate(urls,1)))
(R/'auditoria-seguimento.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
shutil.copy2('[caminho local]
try:
 from pypdf import PdfReader
 p=PdfReader(R/'evidencias/ubersuggest-ranking.pdf');txt='\n'.join(x.extract_text() for x in p.pages)
 (R/'evidencias/ubersuggest-ranking-texto.txt').write_text(txt,encoding='utf8');print('PDF',len(p.pages),txt)
except ImportError:print('pypdf indisponível')
print(json.dumps([{'url':d['url_solicitada'],'status':d.get('status_http'),'final':d.get('url_final'),'title':d.get('titulo'),'erro':d.get('erro_coleta')} for d in data],ensure_ascii=False))
