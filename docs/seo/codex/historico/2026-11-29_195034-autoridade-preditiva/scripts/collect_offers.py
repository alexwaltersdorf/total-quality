from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request,urlopen
from urllib.parse import urljoin,urlsplit
import json,re,hashlib
S=Path('[caminho local]
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
groups=[
 ('laboratorial','Laboratorial',r'\b(laborator\w*|hemograma\w*|sangue|tgo|tgp|tsh|t4|t4l|glicose|glicemia|colesterol|triglicerides|ferritina|vitamina|urina|eas|urocultura|sexagem|hcg|creatinina|hba1c|ast|ggt)\b',['/laboratorio-caraguatatuba','/exames/exames-de-sangue','/exames/hemograma','/exames/sexagem-fetal']),
 ('ultrassom','Ultrassonografia',r'\b(ultrassom|ultrassonografia|usg|doppler)\b',['/exames/ultrassonografia']),
 ('tomografia','Tomografia',r'\b(tomografia|tomografico|tomografo)\b',['/exames/tomografia-computadorizada']),
 ('raio-x','Raio-X',r'\b(raio\s*-?\s*x|radiografia\w*)\b',['/exames/raio-x']),
 ('ecg','Eletrocardiograma',r'\b(ecg|eletrocardiograma\w*)\b',['/exames/eletrocardiograma']),
 ('eeg','Eletroencefalograma',r'\b(eeg|eletroencefalograma\w*)\b',['/exames/eletroencefalograma']),
 ('espirometria','Espirometria',r'\b(espirometria|espirometrico)\b',['/exames/espirometria']),
 ('mapa','MAPA',r'\bmapa\b.*\b(24|pressao|arterial|caragua\w*)\b|\bmonitorizacao ambulatorial\b',['/exames/mapa']),
 ('holter','Holter',r'\bholter\b',['/exames/holter']),
 ('toxicologico','Toxicológico',r'\b(toxicologico\w*|toxicologia)\b',['/exames/exame-toxicologico']),
 ('endocrinologia','Endocrinologia',r'\bendocrino\w*\b',['/especialidades/endocrinologista']),
 ('gastroenterologia','Gastroenterologia',r'\b(gastro|gastroenterolog\w*|gastrolog\w*)\b',['/especialidades/gastroenterologista']),
 ('cardiologia','Cardiologia',r'\bcardiolog\w*\b',['/especialidades/cardiologista']),
 ('pediatria','Pediatria',r'\bpediatr\w*\b',['/especialidades/pediatra']),
 ('ocupacional','Medicina do trabalho',r'\b(ocupacional|ocupacionais|admissional|aso)\b|medicina do trabalho',['/especialidades/medicina-do-trabalho','/exames/exame-admissional']),
 ('bioimpedancia','Bioimpedância',r'\bbioimpedancia\b',['/bioimpedancia']),
 ('checkup','Check-up',r'\bcheck\s*-?\s*up\b',['/checkup'])]
registry={'version':'1.0.0','reviewed_at':'2026-11-29','source_context':'Clínica de medicina diagnóstica e consultas em Caraguatatuba; oferta publicada deve ser confirmada antes de campanha.','grouping_method':'Regras explícitas revisáveis; não é modelo semântico treinado. Consultas com múltiplos serviços ficam ambíguas.','groups':[{'id':i,'name':n,'pattern':pat,'core_paths':paths,'offer_status':'oferta_publicada_validacao_operacional_pendente'} for i,n,pat,paths in groups],'exceptions':[{'id':'mamografia','pattern':r'\bmamograf\w*\b','status':'oferta_pendente','reason':'Rota redireciona para ultrassonografia; não promover como disponível até confirmação.'},{'id':'ressonancia-eco-ergometrico','pattern':r'\b(ressonancia|ecocardiograma|ergometrico)\b','status':'nao_promover_sem_confirmacao','reason':'Painel relata pedidos de exames não oferecidos; não inferir oferta a partir de especialidade.'}]}
save(S/'assets/mapa-servicos-seo.json',registry);save(R/'inputs/service-map.json',registry)
old=json.loads((OLD/'auditoria-http.json').read_text(encoding='utf8'));existing={x['url_solicitada']:x for x in old}
class Page(HTMLParser):
 def __init__(self):super().__init__();self.skip=0;self.heading=None;self.hbuf=[];self.headings=[];self.text=[];self.links=[];self.anchor=None;self.canonical=[];self.robots=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t in ('script','style','noscript'):self.skip+=1
  if t in ('h1','h2','h3'):self.heading=t;self.hbuf=[]
  if t=='a':self.anchor={'href':a.get('href',''),'text':''}
  if t=='link' and a.get('rel')=='canonical':self.canonical.append(a.get('href'))
  if t=='meta' and a.get('name')=='robots':self.robots.append(a.get('content'))
 def handle_endtag(self,t):
  if t in ('script','style','noscript'):self.skip=max(0,self.skip-1)
  if t==self.heading:self.headings.append({'tag':t,'text':' '.join(self.hbuf)});self.heading=None
  if t=='a' and self.anchor:self.links.append(self.anchor);self.anchor=None
 def handle_data(self,s):
  if self.skip:return
  s=' '.join(s.split())
  if not s:return
  self.text.append(s)
  if self.heading:self.hbuf.append(s)
  if self.anchor:self.anchor['text']+=' '+s
def fetch(path):
 url='https://totalquality.med.br'+path;now=datetime.now(timezone.utc).isoformat()
 try:
  if url in existing:
   x=existing[url];source=OLD/x['evidencia_arquivo'];raw=source.read_text(encoding='utf8');status=x['status_http'];final=x['url_final'];method='HTML reutilizado da coleta semanal de hoje';when=x['consultado_em']
  else:
   with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0 TotalQuality SEO read-only audit'}),timeout=30) as res:raw=res.read().decode('utf8');status=res.status;final=res.url
   method='HTTP GET público';when=now
  name='pagina-'+hashlib.sha256(path.encode()).hexdigest()[:12]+'.html';(R/'evidencias'/name).write_text(raw,encoding='utf8');p=Page();p.feed(raw)
  return {'path':path,'url':url,'status':status,'final_url':final,'method':method,'observed_at':when,'evidence':'evidencias/'+name,'canonical':p.canonical,'robots':p.robots,'headings':p.headings,'links':p.links,'text_excerpt':' '.join(p.text)[:1600],'text_chars':len(' '.join(p.text)),'html_sha256':hashlib.sha256(raw.encode()).hexdigest()}
 except Exception as e:return {'path':path,'url':url,'status':None,'error':type(e).__name__+': '+str(e),'observed_at':now}
extra=['/blog/siglas-exames-laboratoriais','/blog/exame-de-urina-eas-como-coletar','/blog/hemograma-completo-o-que-avalia','/blog/exames-de-sangue-guia-completo','/blog/eletrocardiograma-o-que-e-como-e-feito','/blog/diferenca-ultrassom-comum-doppler','/blog/ultrassom-de-tireoide']
paths=list(dict.fromkeys([p for g in registry['groups'] for p in g['core_paths']]+extra))
with ThreadPoolExecutor(max_workers=4) as pool:audits=list(pool.map(fetch,paths))
save(R/'inputs/content-audit.json',audits)
print(json.dumps({'groups':len(groups),'paths':len(paths),'ok':sum(x['status']==200 for x in audits),'issues':[x for x in audits if x['status']!=200]},ensure_ascii=False))
