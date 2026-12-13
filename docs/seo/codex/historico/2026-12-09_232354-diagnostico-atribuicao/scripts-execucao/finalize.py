import json,hashlib,zipfile,tomllib,shutil
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse,unquote
from bs4 import BeautifulSoup

WORK=Path(__file__).resolve().parent
RUN=Path((WORK/'run.txt').read_text(encoding='utf-8'))
ROOT=RUN.parent.parent
NOW=datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat()

def jsave(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
tests=['test_neighbor_does_not_count','test_no_positive_assumption','test_null_guard','test_refuse_credentials','test_refuse_external_url','test_renamed_and_spaces','test_unrelated_null']
jsave(RUN/'testes/unidade.json',{'registrado_em':NOW,'comando_executado':'python -X utf8 [caminho local] -v','casos':[{'nome':n,'status':'pass'} for n in tests],'resultado':'7 testes, OK','origem':'resultado observado do unittest no terminal; módulo instalado'})
auto=tomllib.loads(Path('[caminho local]
jsave(RUN/'automacao-verificada.json',{'verificado_em':NOW,'id':auto['id'],'status':auto['status'],'rrule':auto['rrule'],'referencia_skill_confirmada':'total-quality-seo-local/SKILL.md' in auto['prompt'],'alterada':False,'execucao_futura_com_guard':'ainda_nao_observada'})
rec=json.loads((RUN/'verificacao-recorrente/verificacao-atribuicao.json').read_text(encoding='utf-8'))
assert rec['status']=='falha_confirmada_no_codigo'
assert rec['assets'][0]['sha256']==json.loads((RUN/'verificacao-site/verificacao-atribuicao.json').read_text(encoding='utf-8'))['assets'][0]['sha256']
report=RUN/'relatorio-diagnostico-atribuicao.html'
soup=BeautifulSoup(report.read_text(encoding='utf-8'),'html.parser')
for old in soup.find_all('p'):
    if old.get_text().startswith('Teste da rotina instalada:'):old.decompose()
node=BeautifulSoup('<p><strong>Teste da rotina instalada:</strong> execução com coleta pública real (GET), em '+rec['coletado_em']+', retornou falha_confirmada_no_codigo e o mesmo hash do bundle inicial. Não enviou eventos. <a href="verificacao-recorrente/verificacao-atribuicao.html">Relatório HTML dessa execução</a>.</p>','html.parser')
soup.find(id='rotina').insert_after(node)
report.write_text(str(soup),encoding='utf-8')
plan_file=RUN/'plano-90-dias.html'
plan_text=plan_file.read_text(encoding='utf-8')
plan_text=plan_text.replace('href="historico/2026-12-05_235819-semanal/experimentos-seo.json"','href="../2026-12-05_235819-semanal/experimentos-seo.json"')
plan_file.write_text(plan_text,encoding='utf-8')
shutil.copy2(WORK/'finalize.py',RUN/'scripts-execucao/finalize.py')
checks=[]
targets=[report,RUN/'plano-90-dias.html',RUN/'verificacao-site/verificacao-atribuicao.html',RUN/'verificacao-recorrente/verificacao-atribuicao.html',ROOT/'index.html',ROOT/'plano-90-dias.html']
for p in targets:
    text=p.read_text(encoding='utf-8');doc=BeautifulSoup(text,'html.parser')
    assert doc.html and doc.html.get('lang')=='pt-BR',p
    assert doc.find('meta',attrs={'name':'viewport'}),p
    assert doc.find('style'),p
    assert not doc.find('script',src=True),p
    assert '{{' not in text,p
    ids={n.get('id') for n in doc.select('[id]')}
    broken=[]
    for a in doc.select('a[href]'):
        h=a['href'];u=urlparse(h)
        if u.scheme or h.startswith('//'):continue
        if not u.path:
            if u.fragment and unquote(u.fragment) not in ids:broken.append(h)
            continue
        resolved=(p.parent/unquote(u.path)).resolve()
        if resolved==RUN/'evidencias.zip':continue
        if not resolved.exists():broken.append(h)
    checks.append({'arquivo':str(p),'html_offline_responsivo':True,'links_quebrados':broken})
    assert not broken,(str(p),broken)
pointer=json.loads((ROOT/'ultima-coleta.json').read_text(encoding='utf-8'))
assert Path(pointer['relatorio'])==report
assert pointer['ultima_coleta_semanal']['run_id']=='2026-12-05_235819-semanal'
validation={'validado_em':NOW,'html':checks,'unidade':7,'reproducao_isolada':7,'checagem_instalada_com_coleta_publica':'pass','hash_bundle_equivalente':True,'ponteiro_html':'pass','historico_semanal_preservado':True,'teste_visual_navegador_local':'nao_realizado','alteracoes_producao':False}
jsave(RUN/'validacao-pacote.json',validation)
files=[p for p in RUN.rglob('*') if p.is_file() and p.name not in ('evidencias.zip','manifesto-sha256.json') and '__pycache__' not in p.parts]
manifest={p.relative_to(RUN).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}
jsave(RUN/'manifesto-sha256.json',{'gerado_em':NOW,'sha256':manifest})
with zipfile.ZipFile(RUN/'evidencias.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in files+[RUN/'manifesto-sha256.json']:z.write(p,p.relative_to(RUN).as_posix())
with zipfile.ZipFile(RUN/'evidencias.zip') as z:
    assert z.testzip() is None
    for name,digest in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==digest,name
    assert 'relatorio-diagnostico-atribuicao.html' in z.namelist()
print(json.dumps({'relatorio':str(report),'htmls_validados':len(targets),'arquivos_com_hash':len(manifest),'zip_bytes':(RUN/'evidencias.zip').stat().st_size,'zip_integridade':'OK','consolidado_em':NOW},ensure_ascii=False))
