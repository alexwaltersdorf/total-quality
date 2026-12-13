from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from html import escape as h
import json,csv,re,shutil,hashlib,zipfile
R=Path(Path('work/seo-weekly-20261206/run.txt').read_text().strip());B=R.parent.parent;S=Path('[caminho local]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
# Preserve the versions used at the start and then synchronize the learned protocol.
for rel in ['SKILL.md','references/aquisicao-paga-e-jornada.md']:
 src=R/'protocolo'/rel;backup=R/'estado-anterior/skill'/rel;backup.parent.mkdir(parents=True,exist_ok=True)
 if not backup.exists():shutil.copy2(src,backup)
 shutil.copy2(S/rel,src);(F/rel).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(S/rel,F/rel)
# The HTML prompt is regenerated from the final reviewed text only.
spec=(S/'references/aquisicao-paga-e-jornada.md').read_text(encoding='utf8');p=R/'protocolo-auditoria.html';txt=p.read_text(encoding='utf8');txt=re.sub(r'<pre>.*?</pre>',lambda _: '<pre>'+h(spec)+'</pre>',txt,flags=re.S);p.write_text(txt,encoding='utf8')
for f in Path('work/seo-weekly-20261206').glob('*.py'):
 t=R/'scripts-execucao'/f.name;t.parent.mkdir(exist_ok=True);shutil.copy2(f,t)
save(R/'proveniencia-execucao.json',{'date':'2026-12-06','source':'Coleta atual; ver datas de referência por fonte.','raw_patients_exported':False,'external_mutations':False,'reports':['relatorio-semanal.html','plano-90-dias.html','protocolo-auditoria.html','modelos/relatorio-modelos.html','crescimento/relatorio-crescimento.html'],'skill_updates':['Releitura de intervalos e maturação; cache; denominadores; falta de atualização da planilha; avisos das plataformas.','Limites atuais Ubersuggest substituem premissa histórica sem mudar projeto.'],'tests':{'ml':5,'seo_growth':8,'acquisition':8,'all_passed':True},'script_hashes':{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in (S/'scripts').glob('*.py') if x.name in ['ml_analysis.py','seo_growth.py','acquisition_analysis.py','seo_data.py']}})
save(R/'observacoes-execucao.json',{'main_change':'Lacuna de atribuição Google passou de seis para 13 dias completos.','current_observations':['GSC 912 cliques/384666 impressões em 28 dias','Meta gastou R$296,23, com erros de anúncio exibidos','GTM v18 mantida; uma configuração pendente','Planilha original continua sem registros após 29/10','Etapas painel não monotônicas em 25 dias da série de 111 dias'],'not_claimed':['Auditoria semântica de todas as conversas','Agendamento confirmado por receita/agenda independente','CAC/ROAS/receita/posição futura','Causalidade das propostas editoriais'],'source_latency':'GSC final até 03/12; painel completo até 04/12 no cache 05/12; Ads/Meta/GA4 calendário até 05/12 sujeito a revisão.'})
cfg=read(R/'configuracao.json');cfg.update(gsc_periods=read(R/'gsc-periodos.json'),panel_periods=read(R/'painel-periodos.json'),paid_periods={k:{j:v[j] for j in ['start','end','timezone']} for k,v in read(R/'aquisicao-dados.json')['periods'].items()},ranking_snapshot='2026-11-30',report_timezone='America/Sao_Paulo',completed_at=datetime.now(timezone.utc).isoformat(),report_scope='SEO + ML + aquisição paga + mensuração + jornada agregada',limitations='Ver fontes-e-limitacoes.json');save(R/'configuracao.json',cfg)
# Prepare all rolling files only after the new HTML exists.
old=read(B/'ultima-coleta.json');current={'run_id':R.name,'data_referencia':'2026-12-06','consolidado_em':datetime.now(timezone.utc).isoformat(),'diretorio':str(R.resolve()),'relatorio':str((R/'relatorio-semanal.html').resolve()),'tipo':'semanal_seo_ml_aquisicao_integrada','status':'concluida_com_limitacoes_e_previsoes_rejeitadas','formato_relatorio':'html','proxima_execucao_prevista':'2026-12-13T00:00:00-03:00','plano_90_dias':str((R/'plano-90-dias.html').resolve()),'zip_evidencias':str((R/'evidencias.zip').resolve())}
pointer={**current,'ultima_coleta_semanal':current,'ultima_extensao_aquisicao':{k:v for k,v in old.items() if k not in ['ultima_coleta_semanal','ultima_extensao_semantica']},'ultima_extensao_semantica':old.get('ultima_extensao_semantica'),'coleta_anterior':old.get('ultima_coleta_semanal',old)}
save(R/'ponteiro-proposto.json',pointer)
pref='historico/'+R.name+'/'
plan=(R/'plano-90-dias.html').read_text(encoding='utf8')
plan=re.sub(r'href="([^"#][^"]*)"',lambda m: 'href="'+(m[1] if urlsplit(m[1]).scheme else pref+m[1])+'"',plan)
(R/'plano-indice-raiz.html').write_text(plan,encoding='utf8')
index=(B/'index.html').read_text(encoding='utf8');addition='<section id="revisao-20261206"><h2>06/12/2026 · SEO, mídia paga e atendimento</h2><p><strong>912 cliques orgânicos em 28 dias; lacuna de atribuição Google agravada para 13 dias.</strong> Anúncios, rastreamento e dados agregados do WhatsApp/Supabase integrados. Previsões não aprovadas.</p><p><a href="'+pref+'relatorio-semanal.html">Abrir relatório HTML de 06/12</a> · <a href="'+pref+'plano-90-dias.html">Plano de 90 dias</a> · <a href="'+pref+'protocolo-auditoria.html">Protocolo</a> · <a href="'+pref+'evidencias.zip">Evidências</a></p></section>'
if 'revisao-20261206' not in index:
 if '<main id="conteudo">' not in index:raise ValueError('Índice sem ponto de inserção reconhecido')
 index=index.replace('<main id="conteudo">','<main id="conteudo">'+addition,1)
(R/'indice-proposto.html').write_text(index,encoding='utf8')
save(B/'ultima-coleta.json',pointer);shutil.copy2(R/'experimentos-seo.json',B/'experimentos-seo.json');(B/'plano-90-dias.html').write_text(plan,encoding='utf8');(B/'index.html').write_text(index,encoding='utf8')
# These two proposed rolling copies are backups, not standalone reports in the run directory.
for name in ['plano-indice-raiz.html','indice-proposto.html']:
 path=R/name;target=R/'estado-atual-raiz'/name;target.parent.mkdir(exist_ok=True);shutil.move(str(path),str(target))
class Audit(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.ids=[];self.external_assets=[];self.lang=False;self.viewport=False;self.style=False
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag=='html':self.lang=a.get('lang')=='pt-BR'
  if tag=='meta' and a.get('name')=='viewport':self.viewport=True
  if tag=='style':self.style=True
  if tag=='a' and 'href'in a:self.links.append(a['href'])
  if tag in ['script','img','iframe','link'] and any(urlsplit(a.get(k,'')).scheme in ['http','https'] for k in ['src','href']):self.external_assets.append((tag,a))
reports=[R/'relatorio-semanal.html',R/'plano-90-dias.html',R/'protocolo-auditoria.html',R/'modelos/relatorio-modelos.html',R/'crescimento/relatorio-crescimento.html']
errors=[];checks=[]
for file in reports:
 text=file.read_text(encoding='utf8');parser=Audit();parser.feed(text)
 if not(parser.lang and parser.viewport and parser.style):errors.append(str(file)+' estrutura incompleta')
 if parser.external_assets:errors.append(str(file)+' dependência remota')
 if '{{TITLE}}' in text or '{{BODY}}' in text:errors.append(str(file)+' placeholder')
 if len(parser.ids)!=len(set(parser.ids)):errors.append(str(file)+' ID duplicado')
 for href in parser.links:
  u=urlsplit(href)
  if not u.scheme and not u.netloc:
   if u.path:
    if Path(u.path).name in ['evidencias.zip','manifesto-sha256.json']:continue
    if not (file.parent/unquote(u.path)).exists():errors.append(str(file)+' link inexistente '+href)
   elif u.fragment and u.fragment not in parser.ids:errors.append(str(file)+' âncora inexistente '+href)
 checks.append({'file':str(file.relative_to(R)),'links':len(parser.links),'offline':not parser.external_assets,'responsive_metadata':parser.viewport})
assert not errors,errors
assert len(read(R/'acoes.json'))==5
assert all(not v.get('future') for v in read(R/'crescimento/resultados-crescimento.json')['models'].values())
assert all(not v.get('future') for v in read(R/'modelos/resultados-modelos.json')['models'].values())
save(R/'validacao-pacote.json',{'status':'aprovado','html':checks,'automated_tests':21,'reconciliations':['Google Ads campaigns 5024.12','Panel 2608 conversations / 111 days','GSC dates 184 unique continuous','Google DB periods/daily sums equal','25 keywords / 150 ranking observations validated'],'visual_review':'Validação estrutural/offline e filtro local; sem visualização por navegador do arquivo local.','errors':errors})
manifest={str(x.relative_to(R)).replace('\\','/'):hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(R.rglob('*')) if x.is_file() and x.name not in ['evidencias.zip','manifesto-sha256.json']}
save(R/'manifesto-sha256.json',{'algorithm':'SHA-256','created_utc':datetime.now(timezone.utc).isoformat(),'files':manifest,'note':'Manifesto e ZIP excluídos do próprio manifesto; referências de índice raiz são snapshots e dependem da pasta raiz.'})
with zipfile.ZipFile(R/'evidencias.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(R.rglob('*')):
  if f.is_file() and f.name!='evidencias.zip':z.write(f,str(f.relative_to(R)))
with zipfile.ZipFile(R/'evidencias.zip') as z:
 assert z.testzip() is None
 assert all(str(f.relative_to(R)).replace('\\','/') in z.namelist() for f in reports)
print(json.dumps({'run':str(R),'html_validated':len(reports),'manifest_files':len(manifest),'zip_bytes':(R/'evidencias.zip').stat().st_size,'pointer_report':read(B/'ultima-coleta.json')['relatorio']},ensure_ascii=False))
