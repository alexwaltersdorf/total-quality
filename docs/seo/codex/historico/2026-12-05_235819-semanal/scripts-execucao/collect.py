from pathlib import Path
from urllib.request import urlopen,Request
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from datetime import datetime,timezone
import csv,json,codecs
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.title=[];self.h1=[];self.descriptions=[];self.canonicals=[];self.robots=[];self.links=[];self.schema_types=[];self.text=[];self.stack=[];self.json_parts=[];self.json_open=False;self.generators=[];self.scripts=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs);self.stack.append(tag)
        if tag=='link' and 'canonical' in a.get('rel',''):self.canonicals.append(a.get('href',''))
        if tag=='meta':
            key=a.get('name','').lower()
            if key=='description':self.descriptions.append(a.get('content',''))
            if key in ('robots','googlebot'):self.robots.append(a.get('content',''))
            if key=='generator':self.generators.append(a.get('content',''))
        if tag=='a' and a.get('href'):self.links.append(a['href'])
        if tag=='script':
            if a.get('src'):self.scripts.append(a['src'])
            if a.get('type')=='application/ld+json':self.json_open=True;self.json_parts=[]
        if tag in ('meta','link','img','br','hr','input','source','area','base','embed','wbr') and self.stack:self.stack.pop()
    def handle_endtag(self,tag):
        if tag=='script' and self.json_open:
            raw=''.join(self.json_parts)
            try:
                obj=json.loads(raw)
                def visit(o):
                    if isinstance(o,dict):
                        if '@type' in o:self.schema_types.append(o['@type'])
                        for v in o.values():visit(v)
                    if isinstance(o,list):
                        for v in o:visit(v)
                visit(obj)
            except Exception:self.schema_types.append('json_invalido_ou_nao_parseado')
            self.json_open=False
        if tag in self.stack:self.stack=self.stack[:len(self.stack)-1-self.stack[::-1].index(tag)]
    def handle_data(self,data):
        if 'title' in self.stack:self.title.append(data)
        if 'h1' in self.stack:self.h1.append(data.strip())
        if self.json_open:self.json_parts.append(data)
        if not any(t in self.stack for t in ('script','style','noscript')) and data.strip():self.text.append(data.strip())
R=Path(Path('work/seo-weekly-20261206/run.txt').read_text(encoding='utf8').strip())
S=Path('[caminho local]
with (S/'assets/palavras-chave.csv').open(encoding='utf8') as f:kw=list(csv.DictReader(f))
urls=list(dict.fromkeys(['https://totalquality.med.br/']+[k['url_alvo'] for k in kw]+['https://totalquality.med.br/exames/exames-de-sangue','https://totalquality.med.br/robots.txt','https://totalquality.med.br/sitemap.xml','http://totalquality.med.br/','https://www.totalquality.med.br/']))
comp=json.loads(Path('outputs/seo-total-quality/historico/2026-11-29_090915-semanal/concorrentes-cadastro.json').read_text(encoding='utf8'))
urls+=['https://totalquality.med.br/exames/mamografia','https://totalquality.med.br/blog/siglas-exames-laboratoriais','https://totalquality.med.br/login','https://totalquality.med.br/medicos','https://blog.totalquality.med.br/','https://blog.totalquality.med.br/sitemap.xml','https://totalquality.med.br/blog']+['https://totalquality.med.br/cartao','https://totalquality.med.br/blog/saude-do-coracao-prevencao']+[c['dominio'] for c in comp['empresas']]+['https://www.multimagem.med.br/unidade-caraguatatuba.asp']

def fetch(item):
 i,u=item;d={'url_solicitada':u,'consultado_em':datetime.now(timezone.utc).isoformat(),'metodo':'HTTP GET público; HTML recebido sem JavaScript'}
 try:
  try:r=urlopen(Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; SEO public audit)'}),timeout=18)
  except HTTPError as e:r=e
  with r:
   b=r.read(4000001);enc=r.headers.get_content_charset() or 'utf8'; enc=enc if enc not in ['.$charset.'] else 'utf8'; t=b.decode(enc,errors='replace');d.update(status_http=r.code,url_final=r.url,content_type=r.headers.get('Content-Type'),x_robots_tag=r.headers.get('X-Robots-Tag'))
  ext='html' if 'html' in (d['content_type'] or '') else 'txt';name=f'evidencias/publico-{i:02}.{ext}';(R/name).write_text(t,encoding='utf8');d['evidencia_arquivo']=name
  if ext=='html':
   p=Page();p.feed(t);d.update(titulo=' '.join(p.title).strip(),h1=p.h1,meta_description=p.descriptions,canonical=p.canonicals,meta_robots=p.robots,links=p.links,schema_types=p.schema_types,scripts=p.scripts,texto_visivel_no_html='\n'.join(p.text),texto_caracteres=sum(map(len,p.text)))
  else:d['conteudo']=t
  d['status_coleta']='coletado'
 except Exception as e:d.update(status_coleta='erro_coleta',erro=str(e))
 return d
with ThreadPoolExecutor(max_workers=4) as pool:data=list(pool.map(fetch,enumerate(urls,1)))
(R/'auditoria-http.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps([{'url':d['url_solicitada'],'http':d.get('status_http'),'title':d.get('titulo'),'h1':d.get('h1'),'canonical':d.get('canonical'),'error':d.get('erro')} for d in data],ensure_ascii=False))
