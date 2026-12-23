from pathlib import Path
from datetime import datetime,timedelta
import json,csv,hashlib,shutil
R=Path(Path('work/seo-weekly-20261129/run.txt').read_text().strip());P=R.parent/'2026-11-22_000446-semanal';S=Path('[caminho local]
def read(p):return json.loads(p.read_text(encoding='utf8'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def writecsv(p,rows,fields=None):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)
sheet=read(R/'dados-agregados/sheet-daily-extended.json')
for x in sheet:
 if 'other_utm' in x:x['other_campaign']=x.pop('other_utm')
save(R/'dados-agregados/sheet-daily-extended.json',sheet)
writecsv(R/'dados-agregados/sheet-daily.csv',sheet)
assert sum(x['total'] for x in sheet)==551
for x in sheet:assert x['total']==sum(x[k] for k in ['google_organic','google_ads','direct','bing_organic','social','referral','other_campaign','unknown'])
def comparative(dim,matched_only=False):
 c=read(R/('evidencias/gsc_queries_current_all.json' if dim=='query' else 'evidencias/gsc_page_current.json'))
 p=read(R/('evidencias/gsc_queries_previous_all.json' if dim=='query' else 'evidencias/gsc_page_previous.json'))
 cm={r['keys'][0]:r for r in c['rows']};pm={r['keys'][0]:r for r in p['rows']};rows=[]
 for key in sorted(cm.keys()&pm.keys() if matched_only else cm.keys()|pm.keys()):
  row={'Consultas mais comuns' if dim=='query' else 'Páginas mais acessadas':key}
  for label,mapping in [('Últimos 28 dias',cm),('28 dias anteriores',pm)]:
   r=mapping.get(key)
   for pt,en in [('Cliques','clicks'),('Impressões','impressions'),('CTR','ctr'),('Posição','position')]:row[label+' '+pt]=(r[en]*(100 if en=='ctr' else 1)) if r else ''
  rows.append(row)
 return rows
writecsv(R/'dados-agregados/gsc-queries.csv',comparative('query',True))
writecsv(R/'gsc-consultas-comparativo-completo.csv',comparative('query'))
writecsv(R/'gsc-paginas-comparativo.csv',comparative('page'))
# Esquema explícito de canais já validado em 22/11; mesmos algoritmos da skill.
shutil.copy2(P/'scripts/ml_analysis.py',R/'scripts/ml_analysis.py')
shutil.copy2(S/'scripts/ml_analysis.py',R/'scripts/ml_analysis-original.py')
save(R/'scripts/proveniencia.json',{'base':str(S/'scripts/ml_analysis.py'),'executado':'ml_analysis.py','alteracao':'Extensão de esquema para referral, other_utm e unknown; algoritmos, sementes e critérios mantidos. Cópia local validada na execução 22/11.','sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'scripts').glob('*.py')}})
panel=list(csv.DictReader((R/'dados-agregados/panel-daily.csv').open(encoding='utf8')))
for x in panel:
 for k in x:
  if k!='date':x[k]=int(x[k])
periods={}
for key,start,end in [('current28','2026-11-01','2026-11-28'),('previous28','2026-10-04','2026-10-31'),('current7','2026-11-22','2026-11-28'),('previous7','2026-11-15','2026-11-21')]:
 a=[x for x in panel if start<=x['date']<=end];periods[key]={'start':start,'end':end,'days':len(a),**{k:sum(x[k] for x in a) for k in ['conversations','replied','exam','date_discussed','scheduled','reported_empty']}}
save(R/'painel-periodos.json',periods)
g=read(R/'evidencias/gsc.json')['rows'];gperiods={}
for key,start,end in [('current28','2026-10-30','2026-11-26'),('previous28','2026-10-02','2026-10-29'),('current7','2026-11-20','2026-11-26'),('previous7','2026-11-13','2026-11-19')]:
 a=[x for x in g if start<=x['keys'][0]<=end];cl=sum(x['clicks'] for x in a);im=sum(x['impressions'] for x in a)
 gperiods[key]={'start':start,'end':end,'days':len(a),'clicks':cl,'impressions':im,'ctr':cl/im,'position_approx':sum(x['position']*x['impressions'] for x in a)/im,'position_note':'Reconstituição ponderada por impressões das posições diárias arredondadas pelo conector; aproximada, não ranking fixo local.'}
save(R/'gsc-periodos.json',gperiods)
save(R/'dados-agregados/planilha-cobertura.json',{'rows':551,'days':48,'first_date':sheet[0]['date'],'last_date':sheet[-1]['date'],'ranges':['Leads!A2:A994','Leads!E2:G994'],'header_range':'Leads!A1:Y1','ui_visible_rows':481,'api_all_underlying_rows':True,'filter_preserved':True,'timezone':'America/Los_Angeles','page_count':len(read(R/'dados-agregados/sheet-pages-coverage.json')['pages']),'no_gsc_current_overlap':True,'v2':'Planilha diferente intitulada Total_Quality_Leads_v2 observada em aba aberta; vínculo e eventual migração não validados, dados não incorporados nesta rotina.'})
print(json.dumps({'panel':periods,'gsc':gperiods,'matched_queries':len(comparative('query',True))},ensure_ascii=False,indent=2))
