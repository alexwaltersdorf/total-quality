from pathlib import Path
from zipfile import ZipFile
from datetime import datetime,timezone
import json,re,csv,shutil
R=Path(Path('work/seo-weekly-20261101/run.txt').read_text())
def js(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf8')
def csvout(p,rows):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
src=Path('[caminho local] (1).zip')
shutil.copy2(src,R/'evidencias/gsc-7dias.zip')
(R/'evidencias/gsc7').mkdir(exist_ok=True)
with ZipFile(src) as z:
 for n in z.namelist():(R/'evidencias/gsc7'/Path(n).name).write_bytes(z.read(n))
for srcname,dst in [('Consultas.csv','gsc-queries.csv'),('Páginas.csv','gsc-pages.csv')]:shutil.copy2(R/'evidencias'/srcname,R/'dados-agregados'/dst)
raw=json.loads((R/'evidencias/painel-diario-ui.json').read_text(encoding='utf8'))
cols=['conversations','replied','exam','date_discussed','scheduled']
rows=[]
for d in raw:
 vals=[int(re.search(r': ([\d.]+) pessoas',v)[1].replace('.','')) for v in d['counts']]
 empty=not vals
 if empty:
  assert 'Sem conversas no período escolhido.' in d['empty'],d
  vals=[0]*5
 assert len(vals)==5 and d['de']==d['ate']
 rows.append({'date':d['de'],**dict(zip(cols,vals)),'reported_empty':int(empty)})
totals={c:sum(r[c] for r in rows) for c in cols}
allp=json.loads((R/'evidencias/painel-periodo-completo.json').read_text(encoding='utf8'))
display=dict(zip(cols,[int(re.search(r': ([\d.]+) pessoas',v)[1].replace('.','')) for v in allp['counts']]))
assert totals==display,(totals,display)
csvout(R/'dados-agregados/panel-daily.csv',rows)
meta={'generated_utc':datetime.now(timezone.utc).isoformat(),'gsc_current':['2026-10-02','2026-10-29'],'gsc_previous':['2026-09-04','2026-10-01'],'gsc_week':['2026-10-23','2026-10-29'],'gsc_previous_week':['2026-10-16','2026-10-22'],'gsc_scope':'Web; todos os países e dispositivos; exportação oficial CSV por interface autenticada','panel_read_at':'2026-10-31T00:03:00-03:00','panel_period':['2026-08-16','2026-10-30'],'panel_excluded':'2026-10-31 incompleto no fechamento informado','panel_all_totals':totals,'panel_completeness_verified':False,'panel_definition':allp['footer'],'sheet_filter_active':True,'sheet_displayed_count':'481 de 551 linhas; contagem de interface não equivale a leads válidos','unavailable':['sheet_daily: conector indisponível, clipboard retornou vazio; filtro preservado'],'no_seo_attribution':True}
js(R/'dados-agregados/metadata.json',meta)
periods={'28_atual':['2026-10-02','2026-10-29'],'28_anterior':['2026-09-04','2026-10-01'],'7_atual':['2026-10-23','2026-10-29'],'7_anterior':['2026-10-16','2026-10-22']}
agg={k:{'start':a,'end':b,**{c:sum(r[c] for r in rows if a<=r['date']<=b) for c in cols}} for k,(a,b) in periods.items()}
js(R/'painel-periodos.json',agg)
gsc={}
for name,root,prefix in [('28',R/'evidencias','Últimos 28 dias'),('7',R/'evidencias/gsc7','Últimos 7 dias')]:
 with (root/'Dispositivos.csv').open(encoding='utf-8-sig') as f:ds=list(csv.DictReader(f))
 prev='28 dias anteriores' if name=='28' else '7 dias anteriores'
 gsc[name]={}
 for p,key in [(prefix,'atual'),(prev,'anterior')]:
  clicks=sum(int(r[p+' Cliques']) for r in ds);imp=sum(int(r[p+' Impressões']) for r in ds)
  gsc[name][key]={'clicks':clicks,'impressions':imp,'ctr_pct':clicks/imp*100,'position_approx':sum(float(r[p+' Posição'])*int(r[p+' Impressões']) for r in ds)/imp}
js(R/'gsc-resumo.json',gsc)
print(json.dumps({'panel':totals,'periods':agg,'gsc':gsc},ensure_ascii=False))
