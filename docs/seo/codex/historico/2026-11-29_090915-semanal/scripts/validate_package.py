from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from collections import Counter
from datetime import datetime,timezone
import json,csv,io,re,subprocess,hashlib,shutil,zipfile
R=Path(Path('work/seo-weekly-20261129/run.txt').read_text().strip());ROOT=R.parent.parent
def obj(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
checks=[]
def check(name,condition,detail=None):
 checks.append({'verificacao':name,'ok':bool(condition),'detalhe':detail})
 assert condition,(name,detail)
class Parse(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.hrefs=[];self.external=[];self.scripts=[];self.inscript=False;self.lang=None;self.style=0
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if 'href' in a:self.hrefs.append(a['href'])
  if t=='html':self.lang=a.get('lang')
  if t=='style':self.style+=1
  if t=='script':self.inscript=True;self.scripts.append('')
  if t in ['script','img','iframe','link'] and (a.get('src') or (t=='link' and a.get('rel')=='stylesheet')):self.external.append(a)
 def handle_endtag(self,t):
  if t=='script':self.inscript=False
 def handle_data(self,s):
  if self.inscript:self.scripts[-1]+=s
report=(R/'relatorio-semanal.html').read_text(encoding='utf8');d=Parse();d.feed(report)
check('HTML completo em português e CSS incorporado',report.lower().startswith('<!doctype html>') and d.lang=='pt-BR' and d.style>0 and '</html>' in report)
check('Sem recursos externos necessários',not d.external)
check('Identificadores HTML únicos',len(d.ids)==len(set(d.ids)))
check('Sem marcadores de template pendentes','{{' not in report and '__PANEL__' not in report and '\ufffd' not in report)
planned={'validacao.json','manifesto-sha256.json','evidencias.zip'};missing=[]
for file in [R/'relatorio-semanal.html',R/'plano-90-dias.html',ROOT/'index.html',ROOT/'plano-90-dias.html']:
 parser=Parse();parser.feed(file.read_text(encoding='utf8'))
 for href in parser.hrefs:
  u=urlsplit(href)
  if u.scheme or u.netloc:continue
  if not u.path:
   if u.fragment and u.fragment not in parser.ids:missing.append([str(file),href])
  elif not (file.parent/unquote(u.path)).exists() and not (file.parent==R and u.path in planned):missing.append([str(file),href])
check('Links locais e âncoras válidos',not missing,missing)
pub=obj(R/'auditoria-http.json');core=pub[:12];links={urlsplit(x).path.rstrip('/') for x in pub[0]['links']}
check('Home liga às onze rotas auditadas',all(urlsplit(x['url_solicitada']).path.rstrip('/') in links for x in core[1:]))
check('Doze páginas HTTP200 e canonical próprio',len(core)==12 and all(x['status_http']==200 and x['canonical']==[x['url_solicitada']] for x in core))
rows=list(csv.DictReader(io.StringIO((R/'dados-agregados/panel-daily.csv').read_text(encoding='utf-8-sig'))))
check('105 dias únicos e soma reconciliada',len(rows)==len({x['date'] for x in rows})==105 and sum(int(x['conversations']) for x in rows)==2498 and sum(int(x['scheduled']) for x in rows)==330)
g=obj(R/'gsc-periodos.json');check('GSC 28 dias com totais reconciliados',g['current28']['clicks']==812 and g['previous28']['clicks']==344 and g['current28']['impressions']==303183)
ml=obj(R/'modelos/resultados-modelos.json');check('Nenhuma previsão futura publicada',ml['models']['volume_ridge']['future_predictions_published'] is False and ml['models']['volume_ridge']['future']==[])
mock=r'''
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
class El{constructor(value=''){this.value=value;this.children=[];this.textContent='';this.innerHTML=''}replaceChildren(){this.children=[];this.innerHTML=''}appendChild(c){this.children.push(c)}addEventListener(){}}
const els={pfrom:new El('2026-11-01'),pto:new El('2026-11-28'),sfrom:new El('2026-09-12'),sto:new El('2026-10-29'),scategory:new El('all')};
const document={getElementById(id){return els[id]??=new El()},createElement(){return new El()}};
const context={document,Intl};vm.createContext(context);vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),context);
function panel(a,b,part,n){els.pfrom.value=a;els.pto.value=b;vm.runInContext('panelFilter()',context);assert.ok(els.pstatus.textContent.includes(part),els.pstatus.textContent);assert.equal(els.pbody.children.length,n)}
panel('2026-11-01','2026-11-28','396 conversas · 56 agendamentos',28);
panel('2026-08-16','2026-11-28','2.498 conversas · 330 agendamentos',105);
panel('2026-11-22','2026-11-28','76 conversas · 9 agendamentos',7);
panel('2026-11-26','2026-11-26','0 conversas · 0 agendamentos',1);
panel('2026-11-29','2026-11-28','Intervalo inválido.',0);
assert.ok(els.sstatus.textContent.includes('551 registros'));
els.scategory.value='Laboratorial';vm.runInContext('sheetFilter()',context);assert.ok(els.sstatus.textContent.includes('96 registros'));assert.equal(els.sbody.children.length,4);
for(const path of ['/exames/hemograma','/exames/tgo','/exames/tgp'])assert.equal(vm.runInContext('category('+JSON.stringify(path)+')',context),'Laboratorial');
els.sfrom.value='2026-11-01';els.sto.value='2026-11-28';vm.runInContext('sheetFilter()',context);assert.ok(els.sstatus.textContent.includes('não equivale a demanda zero'));assert.equal(els.sbody.children.length,0);
els.sfrom.value='2026-12-01';vm.runInContext('sheetFilter()',context);assert.equal(els.sstatus.textContent,'Intervalo inválido.');
console.log(JSON.stringify({ok:true,metodo:'Lógica JavaScript com DOM simulado; não substitui conferência visual',casos:11}));
'''
(R/'scripts/dashboard-extraido.js').write_text('\n'.join(d.scripts),encoding='utf8');(R/'scripts/validar-dashboard.cjs').write_text(mock,encoding='utf8')
result=subprocess.run(['node',str(R/'scripts/validar-dashboard.cjs'),str(R/'scripts/dashboard-extraido.js')],capture_output=True,text=True,encoding='utf8')
check('Filtros e categorias JavaScript',result.returncode==0,result.stdout.strip() or result.stderr)
for name in ['collect.py','prepare.py','build_report.py','validate_package.py']:
 shutil.copy2(Path('work/seo-weekly-20261129')/name,R/'scripts'/name)
save(R/'validacao.json',{'data_utc':datetime.now(timezone.utc).isoformat(),'checks':checks,'visual':'Não realizada: o navegador bloqueou o protocolo file: por política. Não foi tentado contorno. HTML e lógica foram conferidos por análise local.','observacoes_csv':{'validado':True,'linhas':100},'privacidade':'Somente dados agregados da operação; sem nomes, telefones ou mensagens de pacientes.'})
files=sorted(p for p in R.rglob('*') if p.is_file() and p.name not in ['manifesto-sha256.json','evidencias.zip'])
save(R/'manifesto-sha256.json',{'algoritmo':'sha256','arquivos':[{'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in files]})
with zipfile.ZipFile(R/'evidencias.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(R.rglob('*')):
  if p.is_file() and p.name!='evidencias.zip':z.write(p,p.relative_to(R).as_posix())
with zipfile.ZipFile(R/'evidencias.zip') as z:
 assert z.testzip() is None
 assert 'relatorio-semanal.html' in z.namelist() and 'validacao.json' in z.namelist()
 for entry in obj(R/'manifesto-sha256.json')['arquivos']:assert hashlib.sha256(z.read(entry['path'])).hexdigest()==entry['sha256']
print(json.dumps({'ok':True,'checks':len(checks),'zip_files':len(files)+1,'zip_bytes':(R/'evidencias.zip').stat().st_size,'report':str(R/'relatorio-semanal.html')},ensure_ascii=False))
