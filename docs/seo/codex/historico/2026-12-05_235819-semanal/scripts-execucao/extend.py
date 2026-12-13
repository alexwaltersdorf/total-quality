from pathlib import Path
from datetime import datetime,timezone
import json
src=Path('work/seo-weekly-20261206/collect.py').read_text(encoding='utf8')
exec(src.split('R=Path(')[0])
R=Path(Path('work/seo-weekly-20261206/run.txt').read_text().strip())
exec('def fetch(item):'+src.split('def fetch(item):',1)[1].split('with ThreadPoolExecutor',1)[0])
data=json.loads((R/'auditoria-http.json').read_text(encoding='utf8'));registry=json.loads((R/'crescimento-inputs/service-map.json').read_text(encoding='utf8'))
existing={x['url_solicitada'] for x in data}
urls=list(dict.fromkeys('https://totalquality.med.br'+p for g in registry['groups'] for p in g['core_paths']))
urls+=[u for u in data[0].get('links',[]) if u.startswith('/blog/')];urls=[('https://totalquality.med.br'+u if u.startswith('/') else u) for u in urls];urls=[u for u in urls if u not in existing]
with ThreadPoolExecutor(max_workers=4) as pool:extra=list(pool.map(fetch,enumerate(urls,101)))
(R/'auditoria-http-adicional.json').write_text(json.dumps(extra,ensure_ascii=False,indent=2),encoding='utf8')
data+=extra
content=[{'url':r['url_solicitada'],'path':r['url_solicitada'].replace('https://totalquality.med.br',''),'status':r.get('status_http','erro'),'headings':[{'tag':'h1','text':v} for v in r.get('h1',[])],'observed_at':r['consultado_em'],'method':r['metodo']} for r in data if r['url_solicitada'].startswith('https://totalquality.med.br/') and 'html' in (r.get('content_type') or '')]
(R/'crescimento-inputs/content-audit.json').write_text(json.dumps(content,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'extra':[{'url':r['url_solicitada'],'status':r.get('status_http'),'h1':r.get('h1')} for r in extra],'redirects':[{k:r.get(k) for k in ['url_solicitada','status_http','url_final']} for r in data if r.get('url_final')!=r['url_solicitada']],'non200':[{k:r.get(k) for k in ['url_solicitada','status_http']} for r in data if r.get('status_http')!=200]},ensure_ascii=False))
