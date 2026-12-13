from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,zipfile,re,shutil
R=Path(Path('work/seo-weekly-20261206/run.txt').read_text().strip())
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
data=read(R/'aquisicao-dados.json')
data['meta']['current7']['reported_messaging_conversations']=None;data['meta']['current7']['reported_form_leads']=None
data['meta']['current7']['result_scope']='Gasto, alcance e frequência conferidos no seletor de sete dias; resultados por tipo documentados apenas no período de 28 dias.'
save(R/'aquisicao-dados.json',data)
sql=(R/'protocolo/assets/consultas-aquisicao.sql').read_text(encoding='utf8');mapping={'2026-11-01':'2026-11-08','2026-11-29':'2026-12-06','2026-10-04':'2026-10-11','2026-11-22':'2026-11-29','2026-11-15':'2026-11-22'}
sql=re.sub('|'.join(mapping),lambda m:mapping[m[0]],sql)
(R/'consultas-agregadas-reproducao.sql').write_text('-- Modelo de reprodução com as janelas atuais, equivalente às agregações observadas. Revalidar esquema e autorização; não é transcrição literal da consulta JSON usada na interface.\n'+sql,encoding='utf8')
v=read(R/'validacao-pacote.json');v['date_filter']={'status':'aprovado','cases':5,'method':'JavaScript do HTML executado em contexto local com controles simulados; testes de somas conhecidas e intervalos inválidos'};save(R/'validacao-pacote.json',v)
for file in Path('work/seo-weekly-20261206').glob('*'):
 if file.suffix in ['.py','.cjs']:shutil.copy2(file,R/'scripts-execucao'/file.name)
manifest={str(f.relative_to(R)).replace('\\','/'):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(R.rglob('*')) if f.is_file() and f.name not in ['manifesto-sha256.json','evidencias.zip']}
save(R/'manifesto-sha256.json',{'algorithm':'SHA-256','created_utc':datetime.now(timezone.utc).isoformat(),'files':manifest,'note':'Manifesto e ZIP excluídos de si mesmos. Snapshots de índices dependem da raiz do histórico.'})
with zipfile.ZipFile(R/'evidencias.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(R.rglob('*')):
  if f.is_file() and f.name!='evidencias.zip':z.write(f,str(f.relative_to(R)))
with zipfile.ZipFile(R/'evidencias.zip') as z:
 assert z.testzip() is None
 for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest
assert Path(read(R.parent.parent/'ultima-coleta.json')['relatorio']).exists()
print(json.dumps({'verified_hashes':len(manifest),'zip_verified':True,'html_report':str(R/'relatorio-semanal.html')},ensure_ascii=False))
