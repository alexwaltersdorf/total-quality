import json, hashlib, re, urllib.request
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urljoin, urlparse
from html.parser import HTMLParser

ROOT=Path('outputs/seo-total-quality')
WORK=Path('work/diagnostico-atribuicao-20261209')
stamp=datetime.now(ZoneInfo('America/Sao_Paulo')).strftime('%Y-%m-%d_%H%M%S')
RUN=ROOT/'historico'/f'{stamp}-diagnostico-atribuicao'
RUN.mkdir(parents=True,exist_ok=False)
(WORK/'run.txt').write_text(str(RUN.resolve()),encoding='utf-8')
(RUN/'publico').mkdir()

class Parser(HTMLParser):
    def __init__(self): super().__init__(); self.scripts=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='script' and d.get('src'): self.scripts.append(d['src'])

def get(url,name):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 SEO-Audit-ReadOnly'})
    with urllib.request.urlopen(req,timeout=30) as r:
        data=r.read(); info={'url':url,'final_url':r.url,'status':r.status,'collected_at':datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat(),'sha256':hashlib.sha256(data).hexdigest(),'size':len(data)}
    (RUN/'publico'/name).write_bytes(data)
    return data.decode('utf-8',errors='replace'),info

html,meta=get('https://totalquality.med.br/','home.html'); p=Parser();p.feed(html)
sources=[meta]; snippets=[]
for s in p.scripts:
    url=urljoin('https://totalquality.med.br/',s)
    if urlparse(url).hostname not in ('totalquality.med.br','www.totalquality.med.br'): continue
    name=f'asset-{len(sources)}.js'
    try:
        code,m=get(url,name);sources.append(m)
        terms=['ads-whatsapp-click','gclid','gbraid','wbraid','sendBeacon','lead-qualificado','lead_qualificado','TQ-','whatsapp_redirect_requested']
        hits={t:code.count(t) for t in terms}
        snippets.append({'url':url,'file':name,'matches':hits})
    except Exception as e: sources.append({'url':url,'error':type(e).__name__})
(RUN/'publico'/'fontes.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2),encoding='utf-8')
(RUN/'publico'/'indices.json').write_text(json.dumps(snippets,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'run':str(RUN),'scripts':p.scripts,'indice':snippets},ensure_ascii=False))
